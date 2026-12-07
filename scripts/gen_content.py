"""Per-lesson content JSON: what the lesson actually teaches, for the exam generator.

Only facts that appear in the lesson: the sound or letter it teaches, the German words
with their meaning, and the German sentences spoken. Nothing invented here.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    path = sys.argv[1]
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "publish", "A1.1")
    lesson = json.load(open(path, encoding="utf-8"))
    sounds, words, sentences = [], [], []
    for b in lesson["blocks"]:
        if b.get("card") == "letter" and b.get("heading", "").startswith("اسم الحرف"):
            sounds.append(b["heading"].split(":", 1)[1].strip())
        if b.get("speaker") == "target":
            text = b["text"].strip()
            bar = (b.get("bar") or "").strip()
            if text and bar and "=" in b.get("onscreen", ""):
                de = b["onscreen"].split("=")[0].strip()
                if de and de not in [w["de"] for w in words]:
                    words.append({"de": de, "meaning_ar": bar})
            elif ("," not in text and len(text.rstrip(".").split()) >= 3
                  and not any(w["de"] == text.rstrip(".") for w in words)):
                sentences.append({"de": text})
    doc = {"id": lesson["id"], "level": lesson.get("level"), "title_ar": lesson.get("title"),
           "teaches": sorted(set(sounds)), "words": words, "sentences": sentences}
    os.makedirs(outdir, exist_ok=True)
    p = os.path.join(outdir, lesson["id"] + ".content.json")
    json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(p, len(doc["teaches"]), "sounds", len(words), "words", len(sentences), "sentences")


if __name__ == "__main__":
    main()
