"""Parallel text-to-speech with edge-tts (free, no key, no card)."""
import asyncio, os, sys, hashlib
import edge_tts

def cache_key(text, voice, rate):
    return hashlib.sha1((voice + "|" + rate + "|" + text).encode("utf-8")).hexdigest()[:20]

async def _synth_one(text, voice, rate, path, retries=3):
    last = None
    for attempt in range(retries):
        try:
            c = edge_tts.Communicate(text, voice, rate=rate)
            await c.save(path)
            if os.path.getsize(path) > 600:
                return True
            last = "tiny file"
        except Exception as e:  # noqa: BLE001
            last = repr(e)
            await asyncio.sleep(1.5 * (attempt + 1))
    print("TTS FAILED", voice, text[:40], last, file=sys.stderr)
    return False

async def _run(items, concurrency):
    sem = asyncio.Semaphore(concurrency)
    async def guard(it):
        async with sem:
            return await _synth_one(it["text"], it["voice"], it["rate"], it["path"])
    return await asyncio.gather(*[guard(i) for i in items])

def synth_many(items, concurrency=6):
    """items: list of dicts with text, voice, rate, path. Skips files already cached."""
    todo = [i for i in items if not (os.path.exists(i["path"]) and os.path.getsize(i["path"]) > 600)]
    if not todo:
        return []
    return asyncio.run(_run(todo, concurrency))
