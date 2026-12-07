"""Voice for the lessons.

Edge TTS only (free, no key), female voices: ar-SY-AmanyNeural for the Fusha
narration and de-DE-TanjaNeural for the German.

There is no offline fallback on purpose: both bundled piper models are male, and
the owner's rule is female voices only, so a clip Edge cannot produce fails the
render loudly instead of shipping a voice he ruled out. Throttling is handled by
waiting and retrying, not by changing voice.
"""
import asyncio
import hashlib
import os
import subprocess
import sys
import time

import edge_tts

PIPER_AR = os.environ.get("PIPER_AR", "")
PIPER_DE = os.environ.get("PIPER_DE", "")
_piper_cache = {}


def cache_key(text, voice, rate):
    return hashlib.sha1((voice + "|" + rate + "|" + text).encode("utf-8")).hexdigest()[:20]


def _ok(path):
    return os.path.exists(path) and os.path.getsize(path) > 600


def _throttled(err):
    t = str(err).lower()
    return any(k in t for k in ("429", "too many", "rate limit", "throttl", "503", "502", "timeout"))


async def _synth_one(text, voice, rate, path, retries=6):
    last = None
    for attempt in range(retries):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate)
            await c.save(path)
            if _ok(path):
                return True
            last = "tiny file"
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            if _throttled(e):
                await asyncio.sleep(min(60, 8 * (attempt + 1)))
                continue
        await asyncio.sleep(1.0 + 1.5 * attempt + 0.4 * attempt)
    print("edge-tts failed for %r: %s" % (text[:40], last), file=sys.stderr)
    return False


async def _run(items, concurrency):
    sem = asyncio.Semaphore(concurrency)

    async def guard(it):
        async with sem:
            return await _synth_one(it["text"], it["voice"], it["rate"], it["path"])

    return await asyncio.gather(*[guard(i) for i in items])


def _piper_model(voice):
    """Offline fallback model for an Edge voice, or "" when none is allowed.

    The owner's rule is female voices only, and both bundled piper models are
    male (ar_JO-kareem, de_DE-thorsten), so no offline fallback is permitted. A
    clip Edge cannot produce is retried on Edge and then fails the render loudly
    rather than shipping a voice the owner ruled out.
    """
    return ""


def piper_say(text, voice, out_mp3):
    """Offline fallback: piper writes a wav, ffmpeg turns it into the same mp3 shape."""
    model = _piper_model(voice)
    if not model or not os.path.exists(model):
        return False
    try:
        if model not in _piper_cache:
            from piper import PiperVoice  # imported lazily, it is heavy
            _piper_cache[model] = PiperVoice.load(model)
        import wave

        wav = out_mp3 + ".wav"
        with wave.open(wav, "wb") as fh:
            _piper_cache[model].synthesize_wav(text, fh)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav,
                        "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "96k", out_mp3],
                       check=True, capture_output=True)
        os.remove(wav)
        return _ok(out_mp3)
    except Exception as e:  # noqa: BLE001
        print("piper failed for %r: %r" % (text[:40], e), file=sys.stderr)
        return False


def synth_many(items, concurrency=2):
    """items: list of dicts with text, voice, rate, path. Skips clips already on disk."""
    todo = [i for i in items if not _ok(i["path"])]
    if not todo:
        return []
    res = asyncio.run(_run(todo, concurrency))
    left = [i for i, ok in zip(todo, res) if not ok]
    if left:
        print("%d clips failed the first pass, waiting 30s then retrying" % len(left), file=sys.stderr)
        time.sleep(30)
        for it in left:
            if not asyncio.run(_synth_one(it["text"], it["voice"], it["rate"], it["path"], retries=4)):
                raise RuntimeError("edge-tts could not produce %r with %s" % (it["text"][:40], it["voice"]))
    return res
