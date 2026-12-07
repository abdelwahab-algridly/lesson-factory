"""Fail the render if a card uses wording the owner has ruled out.

Owner's rule, given 2026-12-07: never write "مس فلان" in any video, slide or
title. Use "المعلمة فلان" for a woman and "المعلم فلان" for a man.

The check looks for a standalone "مس" token in any string that reaches a card.
It is deliberately narrow: "خمس" and other words that merely contain the letters
are fine, so only a token standing on its own fails.
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANNED = re.compile(r"(?<![\u0621-\u064A])مس(?![\u0621-\u064A])")


def drawn_strings(lesson):
    for b in lesson.get("blocks", []):
        for k in ("onscreen", "heading", "sub", "big", "text"):
            if b.get(k):
                yield b["n"], k, b[k]
        for r in b.get("rows") or []:
            for k in ("word", "tr"):
                if r.get(k):
                    yield b["n"], "row." + k, r[k]
        for o in b.get("options") or []:
            yield b["n"], "option", o
    if lesson.get("title"):
        yield 0, "title", lesson["title"]


def main():
    bad = []
    for path in sorted(glob.glob(os.path.join(ROOT, "lessons", "**", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as fh:
            lesson = json.load(fh)
        for n, field, text in drawn_strings(lesson):
            if BANNED.search(text):
                bad.append("%s block %s %s: %s" % (os.path.relpath(path, ROOT), n, field, text[:120]))
    if bad:
        print("BANNED WORDING: write المعلمة/المعلم instead of مس")
        for line in bad:
            print("  " + line)
        return 1
    print("wording check ok: no standalone مس in any card text")
    return 0


if __name__ == "__main__":
    sys.exit(main())
