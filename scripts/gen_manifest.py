"""Write /manifest.json for one level, in the schema the platform consumes.

Shape: {"schema":1,"level":"A1.1","videos":[{id, slot, block, title_de, title_ar,
duration_s, status, video, poster, vtt{...}, pdf}]}
Paths are relative to the Pages project root; the platform serves one project per level.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Absolute URLs are required: the platform page and the media live on two
# different Pages projects, so a relative path in the manifest points at the
# wrong host. Set ZIEL_BASE to the media project's origin.
BASE = os.environ.get("ZIEL_BASE", "").rstrip("/")


def U(path):
    return BASE + path if BASE else path
LANGS = ["de", "ar", "en", "fr", "it", "es", "tr", "ru"]

# German titles for the twelve sound lessons of A1.1
TITLE_DE = {
    1: "Das Alphabet und die Namen der Buchstaben",
    2: "Kurze Vokale: a e i o u ä ö ü",
    3: "Lange Vokale: aa ee ie oo uh",
    4: "Diphthonge: ei ai eu äu au",
    5: "Die Laute sch s z ß",
    6: "Die beiden ch-Laute und h",
    7: "Konsonantenverbindungen: sp st pf ts qu ng nk",
    8: "Die Buchstaben p v w j",
    9: "Die Buchstaben r und l",
    10: "Auslautverhärtung: b p, d t, g k",
    11: "Wortbetonung und Vokallänge",
    12: "Wiederholung und Test",
}
BLOCKS = {n: "sounds" for n in range(1, 13)}


def main():
    lang_code, level = sys.argv[1], sys.argv[2]
    outdir = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "publish", level)
    ldir = os.path.join(ROOT, "lessons", lang_code, level)
    videos = []
    for fn in sorted(os.listdir(ldir)):
        if not fn.endswith(".json"):
            continue
        lesson = json.load(open(os.path.join(ldir, fn), encoding="utf-8"))
        lid = lesson["id"]
        num = int(lid.split("-")[1])
        vtt = {}
        for lg in LANGS:
            if os.path.exists(os.path.join(ROOT, "subs", lg, lid + ".vtt")):
                vtt[lg] = U("/%s.%s.vtt" % (lid, lg))
        meta = os.path.join(outdir, lid + ".meta.json")
        dur = None
        if os.path.exists(meta):
            dur = round(json.load(open(meta, encoding="utf-8"))["duration_sec"])
        videos.append({
            "id": lid,
            "slot": num,
            "block": BLOCKS.get(num, "sounds"),
            "title_de": TITLE_DE.get(num, ""),
            "title_ar": lesson.get("title"),
            "duration_s": dur or lesson.get("duration_target_sec"),
            "status": "published" if os.path.exists(os.path.join(outdir, lid + ".mp4")) else "planned",
            "video": U("/%s.mp4" % lid),
            "poster": U("/%s.jpg" % lid),
            "vtt": vtt,
            "pdf": U("/%s.pdf" % lid),
        })
    os.makedirs(outdir, exist_ok=True)
    doc = {"schema": 1, "level": level, "videos": videos}
    p = os.path.join(outdir, "manifest.json")
    json.dump(doc, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(p, len(videos), "videos")


if __name__ == "__main__":
    main()
