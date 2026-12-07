"""Build one VTT subtitle track per language from a rendered lesson's meta.json.

The German is spoken and stays on the board; each track carries the meaning of the
spoken German in one language, with the same cue timing as the audio.
"""
import json
import os
import sys

LANGS = ["de", "ar", "en", "fr", "it", "es", "tr", "ru"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen_scripts as G  # noqa: E402

NAME_TO_LATIN = {v["name"]: G.LATIN_NAMES.get(k, k) for k, v in G.LETTERS.items()}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def stamp(sec):
    h = int(sec // 3600)
    m = int(sec % 3600 // 60)
    s = sec % 60
    return "%02d:%02d:%06.3f" % (h, m, s)


def cues(timeline, lexicon):
    out = []
    for b in timeline:
        if b.get("speaker") != "target":
            continue
        bar = (b.get("bar") or "").strip()
        if not bar:
            continue
        out.append({"start": b["start"], "end": b["end"], "bar": bar,
                    "de": (b.get("text") or "").strip()})
    return out


def vtt(rows, lang, lexicon):
    lines = ["WEBVTT", ""]
    for r in rows:
        if lang == "de":
            text = r["de"]
        elif lang == "ar":
            text = r["bar"]
        else:
            text = lexicon.get(r["bar"], {}).get(lang)
        if not text and lang != "ar":
            text = NAME_TO_LATIN.get(r["bar"], "")
        if not text and lang != "de":
            text = lexicon.get(r["bar"], {}).get("en") or ""
        if not text:
            continue
        lines.append("%s --> %s" % (stamp(r["start"]), stamp(r["end"])))
        lines.append(text)
        lines.append("")
    return "\n".join(lines)


def main():
    meta_path = sys.argv[1]
    meta = json.load(open(meta_path, encoding="utf-8"))
    lexicon = json.load(open(os.path.join(ROOT, "subs", "lexicon.json"), encoding="utf-8"))
    rows = cues(meta["timeline"], lexicon)
    missing = sorted({r["bar"] for r in rows if r["bar"] not in lexicon})
    lid = meta["lesson"]
    for lang in LANGS:
        d = os.path.join(ROOT, "subs", lang)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, lid + ".vtt"), "w", encoding="utf-8") as fh:
            fh.write(vtt(rows, lang, lexicon))
    print(json.dumps({"lesson": lid, "cues": len(rows), "languages": LANGS,
                      "missing_from_lexicon": missing[:12],
                      "missing_count": len(missing)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
