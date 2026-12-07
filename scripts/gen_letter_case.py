#!/usr/bin/env python3
"""Build one letter video from the per-letter case model (scripts/cases_de.py).

Usage: python3 scripts/gen_letter_case.py A 1 lessons/de/A1.1_new

The five cases he asked for, in order: the name and the type, how many sounds,
the length rules (vowels) or the variants (consonants), the neighbours, the three
positions, and one example for each case. Arabic narration never carries German;
every German string is a separate block for the German voice.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from cases_de import CASES
from gen_scripts import LATIN_NAMES, NAMES, PHONEMES
from words_de import shown as de_shown

VOWEL_KEYS = set("AEIOUÄÖÜ")


def letter_lesson(key, num):
    c = CASES[key]
    low = key.lower()
    latin = LATIN_NAMES.get(key, key)
    ph = PHONEMES.get(key, "")
    is_v = key in VOWEL_KEYS
    term = "Vokal" if is_v else "Konsonant"
    head = {"big": "%s %s" % (key, low),
            "heading": "%s · %s · %s" % (latin, ph, term)}
    blocks = []

    def add(speaker, text, onscreen="", card="letter", extra=None, use_head=True):
        blk = {"n": len(blocks) + 1, "speaker": speaker, "text": text,
               "onscreen": onscreen, "card": card}
        if use_head and card == "letter":
            blk.update(head)
        if extra:
            blk.update(extra)
        blk.setdefault("bar", "")
        blocks.append(blk)

    # 0. title
    add("title",
        "نأخذ اليوم حرفاً واحداً بكل حالاته: أصواته، وما يجعله طويلاً أو قصيراً، وما يفعله به الحرف المجاور، ثم مواضعه في الكلمة، ومثال لكل حالة." ,
        "الحرف %s %s" % (NAMES.get(key, key), key), "title",
        {"sub": "الدرس %d · A1.1" % num, "bar": ""}, use_head=False)

    # 1. the letter, its name, its type
    add("narration", "هذا الحرف. اسمه بالألماني:")
    add("target", "%s. %s." % (latin, latin), "", "letter",
        {"bar": latin, "rate": "-12%"})
    add("narration", "هذا الحرف %s، ويعطي %s." % (
        "صوت متحرك" if is_v else "صوت ساكن",
        "أكثر من صوت، وسنأخذ كل حالة" if len(c["sounds"]) > 1 else "صوتاً واحداً"))
    add("target", "%s. %s." % (term, term), "", "letter",
        {"ar_line": "صوت متحرك" if is_v else "صوت ساكن", "bar": term, "rate": "-12%"})

    # 2. how many sounds, one by one
    add("narration", "كم صوتاً يعطيه؟ يعطي %s. نأخذها واحدة واحدة." % (
        "صوتين" if len(c["sounds"]) == 2 else "%d أصوات" % len(c["sounds"])))
    for label, ipa, note in c["sounds"]:
        # the IPA goes in the Latin heading, the Arabic line stays Arabic only:
        # a mixed line gets reordered and reads as nonsense
        add("narration", "%s: %s." % (label, note), "", "letter",
            {"heading": "%s · %s · %s" % (latin, ipa, term), "ar_line": label, "bar": ""})

    # 3. the rules that decide long or short (vowels) or the variants
    rules = c.get("long_rules") or []
    shorts = c.get("short_rules") or []
    if rules or shorts:
        add("narration",
            "ما الذي يجعل الصوت طويلاً وما الذي يجعله قصيراً؟ كل قاعدة مع مثالها بصوت ألماني.")
        for word, note, tr in rules + shorts:
            full = de_shown(word)
            card = {"ar_line": note, "bar": tr}
            add("narration", "%s." % note, full, "board", card, use_head=False)
            add("target", "%s. %s." % (full, full), full, "board",
                dict(card, rate="-12%", extra_pause=0.8), use_head=False)

    # 4. what a neighbouring letter does to it
    if c.get("neighbours"):
        add("narration", "وماذا يفعل الحرف الذي قبله أو بعده؟")
        for letters, ipa, w, note, tr in c["neighbours"]:
            full = de_shown(w)
            head2 = "%s %s" % (letters, ipa)
            card = {"heading": head2, "ar_line": note, "bar": tr}
            add("narration", "%s." % note, full, "board", card, use_head=False)
            add("target", "%s. %s." % (full, full), full, "board",
                dict(card, rate="-12%", extra_pause=0.8), use_head=False)

    # 5. the three positions
    add("narration", "والموضع في الكلمة يغيّر النطق أيضاً. البداية، ثم الوسط، ثم النهاية.")
    for pos, w, tr in c["positions"]:
        full = de_shown(w)
        add("narration", "%s:" % pos, "", "board", {"ar_line": ""}, use_head=False)
        add("target", "%s. %s." % (full, full), full, "board",
            {"ar_line": tr, "bar": tr, "rate": "-12%", "extra_pause": 0.8}, use_head=False)

    # 6. one example for every case
    add("narration", "الآن مثال واحد لكل حالة أخذناها. استمع وكرر.")
    for case, w, tr in c["examples"]:
        full = de_shown(w)
        add("narration", "%s:" % case, "", "board", {"ar_line": ""}, use_head=False)
        add("target", "%s. %s." % (full, full), full, "board",
            {"ar_line": tr, "bar": tr, "rate": "-12%", "extra_pause": 0.8}, use_head=False)

    # 7. practice pass: every example again, with room to repeat it
    add("narration", "نكرر الآن كل الأمثلة مرة أخيرة. بعد كل كلمة لك وقت تكرر فيه بصوت عالٍ.")
    for case, w, tr in c["examples"]:
        full = de_shown(w)
        add("target", "%s." % full, full, "board",
            {"ar_line": tr, "bar": tr, "rate": "-12%", "extra_pause": 2.5}, use_head=False)

    # 8. the words on one card
    rows = [{"word": de_shown(w), "tr": tr} for _case, w, tr in c["examples"]]
    add("narration", "هذه كلمات الدرس في قائمة واحدة. اقرأها بعدي.",
        "كلمات الدرس", "wordlist", {"rows": rows, "bar": "كلمات الدرس"}, use_head=False)

    # 9. close
    add("narration", "انتهى هذا الحرف. في الدرس القادم نأخذ حرفاً آخر بكل حالاته.",
        "الدرس القادم", "title", {"sub": "إلى اللقاء", "bar": ""}, use_head=False)

    return {
        "id": "a11-%03d" % num,
        "title": "الحرف %s: كل حالاته" % latin,
        "lang": "de", "level": "A1.1",
        "footer": "الدرس %d · A1.1" % num,
        "duration_window_sec": [300, 420],
        "duration_target_sec": 360,
        "blocks": blocks,
    }


def main():
    key, num, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    os.makedirs(outdir, exist_ok=True)
    doc = letter_lesson(key, num)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "languages.json"), encoding="utf-8") as fh:
        lang = json.load(fh)["de"]
    doc["voice"] = {"narration": lang["narration_voice"],
                    "target": lang["target_voice"]}
    p = os.path.join(outdir, doc["id"] + ".json")
    with open(p, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False, indent=1)
    print("wrote", p, len(doc["blocks"]), "blocks")


if __name__ == "__main__":
    main()
