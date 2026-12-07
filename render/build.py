"""Build one lesson video from a lesson JSON file.

    python render/build.py --lesson lessons/de/A1.1/a11-001.json --out out/a11-001.mp4

Pipeline per lesson:
  1. voice: one mp3 per block with edge-tts, several clips in parallel
  2. cards: one PNG per block, drawn with Pillow
  3. blocks: ffmpeg makes a short mp4 per block (static card + moving mouth)
  4. concat: all blocks joined into one 1280x720 mp4
  5. check: ffprobe duration, written to a .meta.json next to the output
"""
import argparse
import json
import re
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from tts import synth_many, cache_key  # noqa: E402
from cards import render_card, render_assets, W, H  # noqa: E402


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError("command failed: %s\n%s" % (" ".join(cmd[:6]), p.stderr[-1500:]))
    return p


DUR_RE = re.compile(r"Duration:\s*(\d+):(\d+):(\d+\.?\d*)")


def probe_duration(path):
    """Duration in seconds of a finished mp4, or of an mp3 clip.

    mutagen only reads mp3: it happily parses an mp4 container as mp3 and returns
    a nonsense length, which is what made a 520 s lesson report 56 s. So the
    mp3 path is used for .mp3 only and ffprobe owns every other container.
    """
    if path.lower().endswith(".mp3"):
        try:
            from mutagen.mp3 import MP3
            return float(MP3(path).info.length)
        except Exception:  # noqa: BLE001
            pass
    try:
        p = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "csv=p=0", path])
        return float(p.stdout.strip())
    except Exception:  # noqa: BLE001
        pass
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", path], capture_output=True, text=True)
    m = DUR_RE.search(p.stderr or "")
    if not m:
        raise RuntimeError("cannot read duration of %s: %s" % (path, (p.stderr or "")[-300:]))
    h, mm, ss = m.groups()
    return int(h) * 3600 + int(mm) * 60 + float(ss)


def probe_safe(path):
    try:
        return probe_duration(path)
    except Exception:  # noqa: BLE001
        return 0.0


def silence(path, seconds):
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
         "-t", "%.3f" % seconds, "-c:a", "libmp3lame", "-b:a", "96k", path])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lesson", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--config", default="languages.json")
    ap.add_argument("--cache", default=".cache")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--fps", type=int, default=12)
    ap.add_argument("--tts-concurrency", type=int, default=2)
    ap.add_argument("--limit", type=int, default=0, help="only build the first N blocks (smoke test)")
    ap.add_argument("--cards-only", action="store_true")
    args = ap.parse_args()

    t_start = time.time()
    with open(args.lesson, encoding="utf-8") as fh:
        lesson = json.load(fh)
    with open(args.config, encoding="utf-8") as fh:
        lang = json.load(fh)[lesson["lang"]]

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    work = os.path.join(args.cache, "work", lesson["id"])
    audio_dir = os.path.join(args.cache, "audio")
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(work, exist_ok=True)

    blocks = lesson["blocks"]
    if args.limit:
        blocks = blocks[:args.limit]
    v_narr = lesson.get("voice", {}).get("narration") or lang["narration_voice"]
    v_targ = lesson.get("voice", {}).get("target") or lang["target_voice"]

    # ---------- 1. voice ----------
    t = time.time()
    items = []
    for i, b in enumerate(blocks):
        text = (b.get("text") or "").strip()
        b["_audio"] = os.path.join(audio_dir, "%s-%03d.mp3" % (lesson["id"], i))
        if not text:
            continue
        voice = v_targ if b.get("speaker") == "target" else v_narr
        rate = b.get("rate") or "+0%"
        b["_voice"] = voice
        b["_rate"] = rate
        key = cache_key(text, voice, rate)
        b["_audio"] = os.path.join(audio_dir, "%s-%s.mp3" % (lesson["id"], key))
        items.append({"text": text, "voice": voice, "rate": rate, "path": b["_audio"]})
    synth_many(items, concurrency=args.tts_concurrency)
    sample = items[0]["path"] if items else None
    print("voice: %d clips requested, sample=%s size=%s" % (
        len(items), sample, os.path.getsize(sample) if sample and os.path.exists(sample) else "missing"),
        flush=True)
    for i, b in enumerate(blocks):
        if not (b.get("text") or "").strip():
            silence(b["_audio"], float(b.get("pause_sec") or 1.2))
    tts_sec = time.time() - t

    # ---------- 2. pacing ----------
    for b in blocks:
        b["_dur"] = probe_safe(b["_audio"])
    # a clip that failed to synthesize gets a second, patient chance here
    bad = [b for b in blocks if b["_dur"] <= 0.05 and (b.get("text") or "").strip()]
    for b in bad:
        synth_many([{"text": b["text"], "voice": b["_voice"], "rate": b["_rate"], "path": b["_audio"]}], concurrency=1)
        b["_dur"] = probe_safe(b["_audio"])
    still = [b["n"] for b in bad if b["_dur"] <= 0.05]
    if still:
        raise RuntimeError("no audio for blocks %s (tts kept failing)" % still)
    for b in blocks:
        b["_dur"] = max(0.4, b["_dur"])
    speech = sum(b["_dur"] for b in blocks)
    target = float(lesson.get("duration_target_sec") or 360)
    win = lesson.get("duration_window_sec") or [300, 420]
    n = len(blocks)
    # extra_pause is fixed per block, so it has to come out of the budget before
    # the gap is shared out; otherwise a lesson lands past the window
    extras = sum(float(b.get("extra_pause") or 0) for b in blocks)
    gap = (target - speech - extras) / n if speech + extras < target else 0.15
    gap = max(0.10, min(gap, 2.5))
    for b in blocks:
        b["_total"] = max(3.6, b["_dur"] + gap + float(b.get("extra_pause") or 0))

    # ---------- 3. cards ----------
    t = time.time()
    for i, b in enumerate(blocks):
        png = os.path.join(work, "card-%03d.png" % i)
        render_card(b, lesson, lang, i + 1, n).save(png)
        b["_card"] = png
    cards_sec = time.time() - t

    if args.cards_only:
        print(json.dumps({"cards": [b["_card"] for b in blocks]}, indent=1))
        return

    # ---------- 4. blocks ----------
    t = time.time()
    fps = args.fps

    def encode(i):
        b = blocks[i]
        out = os.path.join(work, "block-%03d.mp4" % i)
        dur = b["_total"]
        run(["ffmpeg", "-y", "-loglevel", "error",
             "-loop", "1", "-framerate", str(fps), "-i", b["_card"],
             "-i", b["_audio"],
             "-map", "0:v", "-map", "1:a",
             "-af", "apad",
             "-t", "%.3f" % dur,
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
             "-pix_fmt", "yuv420p", "-r", str(fps), "-g", str(fps * 2),
             "-video_track_timescale", "12800",
             "-c:a", "aac", "-ar", "48000", "-ac", "2", "-b:a", "128k",
             out])
        return out

    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        parts = list(ex.map(encode, range(len(blocks))))
    encode_sec = time.time() - t

    # ---------- 5. concat ----------
    t = time.time()
    listfile = os.path.join(work, "list.txt")
    with open(listfile, "w", encoding="utf-8") as fh:
        for p in parts:
            fh.write("file '%s'\n" % os.path.abspath(p))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", listfile, "-c", "copy", "-movflags", "+faststart", args.out])
    concat_sec = time.time() - t

    final = probe_duration(args.out)
    total = time.time() - t_start
    timeline, acc = [], 0.0
    for b in blocks:
        d = float(b["_total"])
        timeline.append({"start": round(acc, 3), "end": round(acc + d, 3),
                         "speaker": b.get("speaker"), "text": b.get("text"),
                         "bar": b.get("bar") or "", "card": b.get("card")})
        acc += d
    meta = {
        "lesson": lesson["id"],
        "timeline": timeline,
        "title": lesson.get("title"),
        "blocks": n,
        "speech_sec": round(speech, 1),
        "gap_sec": round(gap, 2),
        "duration_sec": round(final, 1),
        "in_window": win[0] <= final <= win[1],
        "size_mb": round(os.path.getsize(args.out) / 1e6, 1),
        "tts_sec": round(tts_sec, 1),
        "cards_sec": round(cards_sec, 1),
        "encode_sec": round(encode_sec, 1),
        "concat_sec": round(concat_sec, 1),
        "total_sec": round(total, 1),
        "workers": args.workers,
        "fps": fps,
    }
    with open(os.path.splitext(args.out)[0] + ".meta.json", "w", encoding="utf-8") as fh:
        json.dump(meta, fh, ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False))
    if not meta["in_window"]:
        print("WARNING: duration %ss outside %s-%ss" % (meta["duration_sec"], win[0], win[1]), file=sys.stderr)


if __name__ == "__main__":
    main()
