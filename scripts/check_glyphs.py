"""Fail if any character the lessons draw has no glyph in the Cairo fonts.

A missing glyph renders as an empty box, which is unreadable on a teaching card.
Run before rendering: python3 scripts/check_glyphs.py
"""
import glob
import json
import os
import sys

from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = [os.path.join(ROOT, "fonts", f) for f in ("Cairo-400.ttf", "Cairo-700.ttf")]
EXTRA = "0123456789/.:%-–—·…«»()؟،"


def used_chars():
    chars = set(EXTRA)
    for path in glob.glob(os.path.join(ROOT, "lessons", "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as fh:
            lesson = json.load(fh)
        for b in lesson.get("blocks", []):
            for k in ("onscreen", "heading", "sub", "big", "text"):
                chars |= set(b.get(k) or "")
            for r in b.get("rows") or []:
                chars |= set(r.get("word", "") + r.get("tr", ""))
            for o in b.get("options") or []:
                chars |= set(o)
        chars |= set(lesson.get("title") or "")
    return {c for c in chars if c not in "\n\t "}


def main():
    chars = used_chars()
    bad = {}
    for path in FONTS:
        cmap = set(TTFont(path).getBestCmap())
        missing = sorted(c for c in chars if ord(c) not in cmap)
        if missing:
            bad[os.path.basename(path)] = missing
    if bad:
        for name, missing in bad.items():
            print("MISSING in %s: %s" % (name, ", ".join("%s (U+%04X)" % (c, ord(c)) for c in missing)))
        return 1
    print("glyph check ok: %d distinct characters, all present in both fonts" % len(chars))
    return 0


if __name__ == "__main__":
    sys.exit(main())
