"""Parallel text-to-speech with edge-tts (free, no key, no card)."""
import asyncio, os, sys, hashlib, time
import edge_tts

def cache_key(text, voice, rate):
    return hashlib.sha1((voice + "|" + rate + "|" + text).encode("utf-8")).hexdigest()[:20]

async def _synth_one(text, voice, rate, path, retries=5):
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
            await asyncio.sleep(2.0 * (attempt + 1))
    print("TTS FAILED", voice, text[:40], last, file=sys.stderr)
    return False

async def _run(items, concurrency):
    sem = asyncio.Semaphore(concurrency)
    async def guard(it):
        async with sem:
            return await _synth_one(it["text"], it["voice"], it["rate"], it["path"])
    return await asyncio.gather(*[guard(i) for i in items])

def synth_many(items, concurrency=4):
    """items: list of dicts with text, voice, rate, path. Skips files already cached."""
    todo = [i for i in items if not (os.path.exists(i["path"]) and os.path.getsize(i["path"]) > 600)]
    if not todo:
        return []
    res = asyncio.run(_run(todo, concurrency))
    # anything that still failed gets one more try, alone, with a pause
    left = [i for i, ok in zip(todo, res) if not ok]
    for it in left:
        time.sleep(3)
        asyncio.run(_synth_one(it["text"], it["voice"], it["rate"], it["path"], retries=2))
    return res
