#!/usr/bin/env python3
"""Pronunciation guard: no Arabic narration line may carry a German letter name,
a German word, or a Latin-letter transliteration. The German voice speaks those.

Usage: python3 scripts/check_pron.py lessons/de/A1.1/a11-001.json [...]
Exit 1 on any violation, so a bad script can never reach a render.
"""
import json, re, sys, glob

LATIN = re.compile(r"[A-Za-zÄÖÜäöüß]")
GERMAN_NAMES = {"Ah","Beh","Tseh","Deh","Eh","Eff","Geh","Ha","Ih","Jott","Kah","El","Em","En","Oh","Peh","Kuh","Err","Es","Teh","Uh","Vau","Weh","Ix","Ypsilon","Zett","Es-zett","Umlaut","Vokal","Konsonant"}

def check(path):
    d = json.load(open(path))
    bad = []
    for i, b in enumerate(d["blocks"]):
        if b.get("speaker") not in ("narration", "title"):
            continue
        t = b.get("text", "")
        if LATIN.search(t):
            bad.append((i, "latin-in-arabic", t[:90]))
        for w in GERMAN_NAMES:
            if re.search(r"(?<![A-Za-z])%s(?![A-Za-z])" % re.escape(w), t):
                bad.append((i, "german-name", t[:90]))
                break
    return bad

rc = 0
for p in sys.argv[1:] or sorted(glob.glob("lessons/de/A1.1/*.json")):
    bad = check(p)
    if bad:
        rc = 1
        print("FAIL", p)
        for i, kind, t in bad[:8]:
            print("  block %d %s: %s" % (i, kind, t))
    else:
        print("ok", p)
sys.exit(rc)
