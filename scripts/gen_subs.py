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
LATIN_NAME_SET = set(G.LATIN_NAMES.values())
# a Latin letter name back to Arabic letters: the AR track never carries a
# transliteration, only Arabic script (German words being taught stay Latin)
AR_NAME = {G.LATIN_NAMES.get(k, k): v["name"] for k, v in G.LETTERS.items()}
TERMS = {
    "Vokal": {"en": "vowel", "fr": "voyelle", "it": "vocale", "es": "vocal",
              "tr": "ünlü", "ru": "гласный"},
    "Konsonant": {"en": "consonant", "fr": "consonne", "it": "consonante",
                  "es": "consonante", "tr": "ünsüz", "ru": "согласный"},
}
AR_TERMS = {"Vokal": "صوت متحرك", "Konsonant": "صوت ساكن"}
import re as _re
AR_LATIN = _re.compile(r"[A-Za-zÄÖÜäöüß]")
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
        bar = r["bar"]
        if lang == "de":
            text = r["de"]
        elif lang == "ar":
            text = AR_TERMS.get(bar) or AR_NAME.get(bar) or bar
            if AR_LATIN.search(text):
                raise SystemExit(
                    "AR track would carry Latin text: %r - letter names go to Arabic "
                    "letters, the sound type to صوت متحرك / صوت ساكن" % text)
        else:
            text = (TERMS.get(bar) or {}).get(lang)
            if not text and bar in LATIN_NAME_SET:
                text = bar
            if not text:
                text = lexicon.get(bar, {}).get(lang)
            if not text:
                text = lexicon.get(bar, {}).get("en") or ""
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
