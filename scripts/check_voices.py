"""Check that no clip in a rendered lesson is a male voice.

Decodes every audio clip used by one lesson and estimates the median fundamental
frequency on voiced frames. Female speech sits well above 150 Hz; a male voice
would pull the median down. Exits non-zero if any clip looks male, so a wrong
voice can never reach a published video unnoticed.

Usage: python3 scripts/check_voices.py <lesson-id> [cache-dir]
"""
import glob
import os
import subprocess
import sys

import numpy as np

SR = 16000


def f0_median(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if x.size < SR // 4:
        return None
    win, hop = int(0.04 * SR), int(0.02 * SR)
    lo, hi = int(SR / 400), int(SR / 70)
    est = []
    for start in range(0, x.size - win, hop):
        frame = x[start:start + win]
        if np.sqrt((frame ** 2).mean()) < 0.01:
            continue
        frame = frame - frame.mean()
        ac = np.correlate(frame, frame, mode="full")[win - 1:]
        if ac[0] <= 0:
            continue
        seg = ac[lo:hi]
        lag = int(np.argmax(seg)) + lo
        if ac[lag] / ac[0] > 0.3:
            est.append(SR / lag)
    return float(np.median(est)) if est else None


def main():
    lesson = sys.argv[1] if len(sys.argv) > 1 else "a11-001"
    cache = sys.argv[2] if len(sys.argv) > 2 else os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".cache", "audio")
    files = sorted(glob.glob(os.path.join(cache, "%s-*.mp3" % lesson)))
    if not files:
        print("no clips found for %s in %s" % (lesson, cache))
        return 1
    male, unknown, vals = [], [], []
    for f in files:
        m = f0_median(f)
        if m is None:
            unknown.append(os.path.basename(f))
        elif m < 140:
            male.append((os.path.basename(f), round(m, 1)))
        else:
            vals.append(m)
    vals_sorted = sorted(vals)
    print("clips: %d, voiced: %d, median f0: %.0f Hz, range %.0f to %.0f Hz" % (
        len(files), len(vals), vals_sorted[len(vals_sorted) // 2], vals_sorted[0], vals_sorted[-1]))
    if unknown:
        print("no voiced frames in %d clips (short words): %s" % (len(unknown), ", ".join(unknown[:5])))
    if male:
        print("MALE-LOOKING CLIPS:")
        for name, m in male:
            print("  %s median %.1f Hz" % (name, m))
        return 1
    print("voice check ok: no clip reads as a male voice")
    return 0


if __name__ == "__main__":
    sys.exit(main())
