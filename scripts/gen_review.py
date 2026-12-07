"""Build the review data for a letter lesson from the shared case tables.

One home per fact: a rule owns its example words; examples[] is the recap list
that points at the rule by id. Every rule carries its reference and the page it
opens at.

Usage: python3 scripts/gen_review.py <KEY> <lesson.json> <out.json>
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cases_de as C  # noqa: E402
from words_de import plural as de_plural, shown as de_shown, singular_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IPA_PATH = os.path.join(ROOT, "review", "ipa_de.json")
IPA_SRC_PATH = os.path.join(ROOT, "review", "ipa_sources.json")

# The vowel length each word actually has, read off its IPA. This is the value
# the data prints; the rule text is not trusted for it.
WORD_LENGTH = {
    "Obst": "long", "Straße": "long", "Kamera": "short", "Blume": "long",
    "Katze": "short", "Haar": "long", "See": "long", "Zahl": "long",
    "Uhr": "long", "Liebe": "long", "Spiel": "long", "Name": "long",
    "Oma": "long", "Kino": "long", "Maß": "long", "Bart": "long",
    "Vater": "long", "Mutter": "short", "sagen": "long", "haben": "long",
    "Haus": "diphthong", "Mai": "diphthong", "Häuser": "diphthong",
    "Mann": "short", "Wasser": "short", "hart": "short", "Feder": "long",
    "Fuß": "long", "heiß": "diphthong", "groß": "long", "schließen": "long",
    "Fluss": "short", "muss": "short", "Bäume": "diphthong", "Füße": "long", "Tasche": "short",
    "Spiel": "long", "Kino": "long",
}
LETTERS = {
    "A": ("A", "Ah", "آه", "Vokal", "صوت متحرك"),
    "E": ("E", "Eh", "إيه", "Vokal", "صوت متحرك"),
    "I": ("I", "Ih", "إي", "Vokal", "صوت متحرك"),
    "O": ("O", "Oh", "أو", "Vokal", "صوت متحرك"),
    "U": ("U", "Uh", "أو", "Vokal", "صوت متحرك"),
    "Ä": ("Ä", "Äh", "إيه", "Vokal", "صوت متحرك"),
    "Ö": ("Ö", "Öh", "إيه", "Vokal", "صوت متحرك"),
    "Ü": ("Ü", "Üh", "أو", "Vokal", "صوت متحرك"),
    "ß": ("ß", "Es-zett", "إس-تسيت", "Konsonant", "صوت ساكن"),
    "B": ("B", "Beh", "بيه", "Konsonant", "صوت ساكن"),
    "D": ("D", "Deh", "ديه", "Konsonant", "صوت ساكن"),
}


def vowel_length(label):
    if "قصير" in label:
        return "short"
    if "طويل" in label:
        return "long"
    return "varies"


def rule_set(key):
    case = C.CASES[key]
    if key in ("A", "E", "I", "O", "U", "Ä", "Ö", "Ü"):
        return [("short", C.SHORT_RULES), ("long", C.LONG_RULES),
                ("special", C.SPECIAL_RULES)]
    return [("special", C.SPECIAL_RULES[:3])]


def word_entry(word, ipa, extra=None, src=None):
    w = de_shown(word)
    lem = w.split()[-1]
    entry = {"word": w, "plural": de_plural(word), "ar": None,
             "ipa": ipa.get(lem), "singular_from": singular_of(w),
             "ipa_source": (src or {}).get(lem, "DWDS (dwds.de/wb/%s)" % lem),
             "vowel_length": WORD_LENGTH.get(lem)}
    if extra:
        entry.update(extra)
    return entry


def build(key, lesson_path):
    lesson = json.load(open(lesson_path, encoding="utf-8"))
    ipa = json.load(open(IPA_PATH, encoding="utf-8")) if os.path.exists(IPA_PATH) else {}
    isrc = json.load(open(IPA_SRC_PATH, encoding="utf-8")) if os.path.exists(IPA_SRC_PATH) else {}
    latin, name_de, name_ar, kind_de, kind_ar = LETTERS[key]
    case = C.CASES[key]
    rules, recap, n = [], [], 0
    for group, items in rule_set(key):
        for r in items:
            n += 1
            rid = "%s-R%02d" % (latin, n)
            ex = word_entry(r["word"], ipa, {"ar": r["tr"]}, isrc)
            rule = {"id": rid, "group": group, "rule_ar": r["spoken"],
                    "source": r["src"], "source_url": C.source_url(r["src"]),
                    "example": ex}
            if r.get("counter"):
                rule["counterexample"] = word_entry(
                    r["counter"], ipa, {"ar": r.get("counter_tr")}, isrc)
            rules.append(rule)
            recap.append(dict(ex, rule_id=rid, role="rule example"))
            if rule.get("counterexample"):
                recap.append(dict(rule["counterexample"], rule_id=rid,
                                  role="counterexample"))
    for cl, w, tr in case["examples"]:
        ex = word_entry(w, ipa, {"ar": tr}, isrc)
        if not any(x["word"] == ex["word"] for x in recap):
            recap.append(dict(ex, rule_id=None, case=cl))
    audio = [{"word": x["word"], "ipa": x["ipa"], "ipa_source": x["ipa_source"],
              "expected_vowel_length": x.get("vowel_length") or vowel_length(""),
              "expected_stress": "first syllable of the stem",
              "rule_id": x.get("rule_id"), "role": x.get("role")} for x in recap]
    return {
        "id": lesson["id"], "level": lesson["level"], "lang": lesson["lang"],
        "letter": {"latin": latin, "name_de": name_de, "name_ar": name_ar,
                   "kind_de": kind_de, "kind_ar": kind_ar, "sounds": case["sounds"]},
        "structure": ["letter and name", "how many sounds",
                      "each sound: its rules with sources",
                      "each rule immediately followed by its example words",
                      "neighbour effects", "positions in the word",
                      "practice pass", "word list recap"],
        "rules": rules,
        "examples": recap,
        "audio_check": audio,
        "ipa_missing": sorted({a["word"] for a in audio if not a["ipa"]}),
        "audio_check_kind": "gross-error alarm only: compares clip length per syllable with the same vowel-length class. It does not hear stress, a schwa or a final -er, and a flag is not a verdict.",
        "plural_rule": "A noun with no used plural shows a dash. Adjectives and verbs have no plural field.",
        "duration_sec": None, "duration_window_sec": lesson.get("duration_window_sec"),
        "blocks": len(lesson["blocks"]), "video_url": None,
        "status": "data for review; video not published",
    }


if __name__ == "__main__":
    key, lesson_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
    data = build(key, lesson_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(data, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d rules, %d words, %d without IPA" % (
        out_path, len(data["rules"]), len(data["examples"]), len(data["ipa_missing"])))
