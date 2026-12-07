"""Estimate a lesson's finished length without encoding video.

Synthesizes every clip (cached, so a second run is instant), sums the speech, and
applies the same pacing rule render/build.py uses: gap = (target - speech) / n,
clamped to 0.10-2.50 s, plus each block's extra_pause.

Usage: python3 scripts/estimate_duration.py lessons/de/A1.1/a11-009.json [...]
"""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "render"))
import build as B  # noqa: E402
from tts import cache_key, synth_many  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache")


def estimate(path):
    lesson = json.load(open(path, encoding="utf-8"))
    win_lo, win_hi = lesson.get("duration_window_sec") or [300, 420]
    blocks = lesson["blocks"]
    adir = os.path.join(CACHE, "audio")
    os.makedirs(adir, exist_ok=True)
    items = []
    for b in blocks:
        text = (b.get("text") or "").strip()
        voice = lesson["voice"]["target"] if b.get("speaker") == "target" else lesson["voice"]["narration"]
        rate = b.get("rate") or "+0%"
        p = os.path.join(adir, "%s-%s.mp3" % (lesson["id"], cache_key(text, voice, rate)))
        b["_audio"] = p
        if text:
            items.append({"text": text, "voice": voice, "rate": rate, "path": p})
    synth_many(items, concurrency=4)
    for b in blocks:
        b["_dur"] = max(0.4, B.probe_duration(b["_audio"]))
    speech = sum(b["_dur"] for b in blocks)
    target = float(lesson.get("duration_target_sec") or 600)
    n = len(blocks)
    extras = sum(float(b.get("extra_pause") or 0) for b in blocks)
    gap = (target - speech - extras) / n if speech + extras < target else 0.15
    gap = max(0.10, min(gap, 2.5))
    total = speech + n * gap + extras
    ok = win_lo <= total <= win_hi
    print("%s blocks=%d speech=%.1fs gap=%.2fs estimate=%.1fs %s" % (
        os.path.basename(path), n, speech, gap, total, "OK" if ok else "OUT OF WINDOW"))
    return ok


if __name__ == "__main__":
    files = sys.argv[1:]
    bad = [f for f in files if not estimate(f)]
    sys.exit(0 if not bad else 1)
