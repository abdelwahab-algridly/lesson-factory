"""Write the per-level manifest the platform reads.

One JSON per level: the lesson list with the exact URLs of the video and of every
subtitle track, plus the player contract. Nothing else is needed to build a page.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANGS = ["ar", "en", "fr", "it", "es", "tr", "ru"]


def main():
    lang_code, level = sys.argv[1], sys.argv[2]
    repo = "abdelwahab-algridly/lesson-factory"
    tag = "videos-de"
    raw = "https://raw.githubusercontent.com/%s/main" % repo
    rel = "https://github.com/%s/releases/download/%s" % (repo, tag)
    ldir = os.path.join(ROOT, "lessons", lang_code, level)
    out = []
    for fn in sorted(os.listdir(ldir)):
        if not fn.endswith(".json"):
            continue
        lesson = json.load(open(os.path.join(ldir, fn), encoding="utf-8"))
        lid = lesson["id"]
        vtt = {}
        for lg in ["de"] + LANGS:
            p = os.path.join(ROOT, "subs", lg, lid + ".vtt")
            if os.path.exists(p):
                vtt[lg] = "%s/subs/%s/%s.vtt" % (raw, lg, lid)
        out.append({
            "id": lid,
            "number": int(lid.split("-")[1]),
            "title": lesson.get("title"),
            "duration_sec": lesson.get("duration_target_sec"),
            "video": "%s/%s.mp4" % (rel, lid),
            "subtitles": vtt,
            "status": "ready" if "de" in vtt else "planned",
        })
    doc = {
        "level": level,
        "language": lang_code,
        "count": len(out),
        "default_subtitle": "auto",
        "fallback_subtitle": "en",
        "german_always_visible": True,
        "storage_key": "lf_lang",
        "lessons": out,
    }
    os.makedirs(os.path.join(ROOT, "manifest", lang_code), exist_ok=True)
    p = os.path.join(ROOT, "manifest", lang_code, level + ".json")
    json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(p, len(out), "lessons")


if __name__ == "__main__":
    main()
