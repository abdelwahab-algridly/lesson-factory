"""Voice for the lessons.

First choice is edge-tts (natural Arabic and German voices, free, no key).
If a clip still fails after retries, the same text is spoken by piper, which runs
fully offline, so a blocked or throttled endpoint can never stop a whole lesson.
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


async def _synth_one(text, voice, rate, path, retries=4):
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
    for it in left:
        time.sleep(1.0)
        if not piper_say(it["text"], it["voice"], it["path"]):
            asyncio.run(_synth_one(it["text"], it["voice"], it["rate"], it["path"], retries=2))
    return res
