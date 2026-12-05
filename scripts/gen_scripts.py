"""Templated script generator for the German A1.1 pronunciation curriculum.

Writes lessons/de/A1.1/a11-0NN.json. Lessons 1-3 are the hand-written pilots and
are left alone unless --force is passed.

The curriculum is a fixed list: letters one by one, then umlauts, then compound
sounds, then vowel length, then consonant clusters, then reading whole words, then
the first sentences. Every lesson keeps the same shape: welcome, what we do today,
one segment per item (sound, example, drill, common mistake), a word list, reading
practice, three quiz questions with answers, a recap, homework and a bridge to the
next lesson.
"""
import argparse
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = {"lang": "de", "level": "A1.1", "teacher": "teacher_f1",
        "voice": {"narration": "ar-EG-SalmaNeural", "target": "de-DE-KatjaNeural"},
        "duration_target_sec": 600}

# name = how the letter is said in German, sound = the Arabic hint, word/tr = first example
LETTERS = {
    "A": dict(name="آه", sound="آه مفتوحة", word="Apfel", tr="تفاحة", more=["Name", "Mann"],
              note="الـ A ليها مدة: طويلة زي Name، وقصيرة زي Mann، والمدة بتغير المعنى"),
    "B": dict(name="بيه", sound="ب", word="Buch", tr="كتاب", more=["bitte", "Ball"],
              note="الـ B في آخر الكلمة بتتحول لـ پ، فـ halb بتتنطق halp"),
    "C": dict(name="تسيه", sound="تس أو كاف", word="Computer", tr="كمبيوتر", more=["Celsius", "circa"],
              note="الـ C لوحدها نادرة: قبل A وO وU بتنطق كاف، وقبل E وI بتنطق تس"),
    "D": dict(name="ديه", sound="د", word="Danke", tr="شكراً", more=["du", "dir"],
              note="الـ D في آخر الكلمة بتتحول لـ ت، فـ Kind بتتنطق Kint"),
    "E": dict(name="إيه", sound="إ مفتوحة", word="Elefant", tr="فيل", more=["Bett", "Beet"],
              note="الـ E تلات حالات: طويلة زي Beet، قصيرة زي Bett، وخفيفة في الآخر زي bitte"),
    "F": dict(name="إف", sound="ف", word="Fisch", tr="سمكة", more=["Frau", "frei"],
              note="الـ V كمان بتتنطق ف، فـ Vater بتتنطق Fater مش ڤاتر"),
    "G": dict(name="جيه", sound="ج", word="Garten", tr="جنينة", more=["gut", "gehen"],
              note="الـ G في آخر الكلمة بتخف لصوت قريب من الخاء، فـ Tag بتتنطق Tach"),
    "H": dict(name="ها", sound="ه", word="Haus", tr="بيت", more=["Hund", "haben"],
              note="الـ H بعد حرف متحرك مبتتنطقش وبتطوّل الحرف، زي Zahl"),
    "I": dict(name="إي", sound="إ", word="ist", tr="هو", more=["Kino", "Fisch"],
              note="الـ I مش آي زي الإنجليزي، دي إ قصيرة أو طويلة"),
    "J": dict(name="يوت", sound="ي", word="Ja", tr="أيوه", more=["Jahr", "jung"],
              note="الـ J بتتنطق ي مش ج، فـ Jahr بتتنطق يار"),
    "K": dict(name="كا", sound="ك", word="Katze", tr="قطة", more=["Kind", "Kaffee"],
              note="خلي الكاف من سقف الحلق، الألماني بيفرق بينها وبين الكاف العادية"),
    "L": dict(name="إل", sound="ل", word="Lampe", tr="لمبة", more=["Liebe", "lila"],
              note="الـ L الألمانية أغمق من العربي، طرف اللسان على سقف الحلق ورا السنان"),
    "M": dict(name="إم", sound="م", word="Mann", tr="راجل", more=["Milch", "Mutter"],
              note="الـ M زي العربي بالظبط، بس خلي الشفتين يقفلوا كامل"),
    "N": dict(name="إن", sound="ن", word="Name", tr="اسم", more=["neun", "nicht"],
              note="الـ N خفيفة، ومتخليش الهوا يطلع من المناخير"),
    "O": dict(name="أو", sound="أو", word="Obst", tr="فاكهة", more=["Sohn", "Sonne"],
              note="الـ O طويلة زي Sohn وقصيرة زي Sonne، والبُق مستدير"),
    "P": dict(name="بيه", sound="پ", word="Papier", tr="ورق", more=["Pilz", "Plan"],
              note="الـ P مختلفة عن الـ B: الـ P فيها نفس هوا، والـ B لأ"),
    "Q": dict(name="كو", sound="كڤ", word="Quelle", tr="مصدر", more=["Quark", "Qualität"],
              note="الـ Q بتيجي دايمًا مع U، وبتتنطق كڤ: Quelle = كڤيله"),
    "R": dict(name="إر", sound="ر", word="Rot", tr="أحمر", more=["Rad", "Reise"],
              note="الـ R الألمانية من الزور، قريبة من الغين الخفيفة في أول الكلمة"),
    "S": dict(name="إس", sound="ز في الأول، س في الآخر", word="Sonne", tr="شمس", more=["Haus", "sagen"],
              note="الـ S في أول الكلمة قبل متحرك بتتنطق ز، وفي آخر الكلمة س"),
    "T": dict(name="تيه", sound="ت", word="Tag", tr="يوم", more=["Tisch", "Tante"],
              note="الـ T زي العربي، ومتخلطها بالـ D"),
    "U": dict(name="أو", sound="أو مضمومة", word="Uhr", tr="ساعة", more=["Mutter", "gut"],
              note="الـ U طويلة زي Uhr وقصيرة زي Mutter، والشفتين مستديرين"),
    "V": dict(name="فاو", sound="ف", word="Vater", tr="أب", more=["vier", "Vogel"],
              note="الـ V غالباً ف، وفي كلمات أجنبية بس بتتنطق ڤ"),
    "W": dict(name="فيه", sound="ڤ", word="Wasser", tr="مياه", more=["Wein", "warm"],
              note="الـ W بتتنطق ڤ، مش و. Wasser = ڤاسر"),
    "X": dict(name="إكس", sound="كس", word="Taxi", tr="تاكسي", more=["Text", "Box"],
              note="الـ X بتتنطق كس، وبتيجي في وسط الكلمة أو آخرها"),
    "Y": dict(name="إبسيلون", sound="إبسيلون", word="Yoga", tr="يوجا", more=["Typ", "System"],
              note="الـ Y في الكلمات الأجنبية بتتنطق ي، وفي كلمات يونانية بتتنق إ"),
    "Z": dict(name="تسيت", sound="تس", word="Zahl", tr="رقم", more=["Zeit", "Zug"],
              note="الـ Z بتتنطق تس مش ز: Zahl = تسال"),
    "Ä": dict(name="آه أوملاوت", sound="إيه مفتوحة", word="Äpfel", tr="تفاح", more=["Bär", "spät"],
              note="الـ Ä قريبة من الفتحة المايلة، زي إيه بس البق أوسع"),
    "Ö": dict(name="أو أوملاوت", sound="أو بشفايف مستديرة", word="Öl", tr="زيت", more=["schön", "König"],
              note="الـ Ö مش موجود في العربي: قول إيه وانت مدوّر شفتيك"),
    "Ü": dict(name="أو أوملاوت", sound="إي بشفايف مستديرة", word="Übung", tr="تمرين", more=["für", "müde"],
              note="الـ Ü قول إي وانت مدوّر شفتيك زي ما بتصفّر"),
    "ß": dict(name="إس تسيت", sound="س", word="Straße", tr="شارع", more=["heißen", "groß"],
              note="الـ ß بتتنطق س عادية، واللي قبلها بيتطول"),
}

SOUNDS = {
    "SCH": dict(name="إس تسيه ها", sound="ش", word="Schule", tr="مدرسة", more=["schön", "Fisch"],
                note="تلات حروف وصوت واحد: ش"),
    "CH": dict(name="تسيه ها", sound="خ أو ش خفيفة", word="Buch", tr="كتاب", more=["ich", "Nacht"],
               note="بعد A وO وU بتتنطق خ، وبعد I وE بتتنطق ش خفيفة"),
    "EI": dict(name="إيه إي", sound="آي", word="ein", tr="واحد", more=["Wein", "mein"],
               note="الـ EI آي، عكس الـ IE اللي إي طويلة"),
    "IE": dict(name="إي إي", sound="إي طويلة", word="Liebe", tr="حب", more=["vier", "Bier"],
               note="الـ IE إي طويلة، ودي أشهر لخبطة للمبتدئ"),
    "AU": dict(name="آه أو", sound="آو", word="Haus", tr="بيت", more=["Baum", "Frau"],
               note="الـ AU آو، صوت واحد مش حرفين"),
    "EU": dict(name="إيه أو", sound="أوي", word="neu", tr="جديد", more=["neun", "Häuser"],
               note="الـ EU والـ ÄU الاتنين أوي"),
    "ST": dict(name="إس تيه", sound="شت في أول الكلمة", word="Stadt", tr="مدينة", more=["Straße", "Sport"],
               note="في أول الكلمة شت، وفي الوسط ست زي Fenster"),
    "SP": dict(name="إس بيه", sound="شب في أول الكلمة", word="Sport", tr="رياضة", more=["Spiel", "spät"],
               note="في أول الكلمة شب، وفي الوسط سب زي Wespe"),
}

VOWELS = {
    "A": ("Staat", "دولة", "Stadt", "مدينة", "آه طويلة مقابل آه قصيرة"),
    "E": ("Beet", "حوض زرع", "Bett", "سرير", "إيه طويلة مقابل إيه قصيرة"),
    "I": ("Miete", "إيجار", "Mitte", "وسط", "إي طويلة مقابل إ قصيرة"),
    "O": ("Sohn", "ابن", "Sonne", "شمس", "أو طويلة مقابل أو قصيرة"),
    "U": ("Uhr", "ساعة", "Mutter", "أم", "أو طويلة مقابل أو قصيرة"),
}

LESSONS = [
    (4, "الحروف الألمانية: L · M · N · O · P · Q", ["L", "M", "N", "O", "P", "Q"]),
    (5, "الحروف الألمانية: R · S · T · U · V · W", ["R", "S", "T", "U", "V", "W"]),
    (6, "آخر الحروف + الأوملاوت: X · Y · Z · Ä · Ö · Ü · ß", ["X", "Y", "Z", "Ä", "Ö", "Ü", "ß"]),
    (7, "الحرف القصير والحرف الطويل: a · e · i · o · u", ["A", "E", "I", "O", "U"]),
    (8, "الأصوات المركبة التانية: ST · SP واللي زيها", ["ST", "SP", "SCH", "CH", "EI", "IE"]),
    (9, "نقرا كلمات كاملة مقطع مقطع", []),
    (10, "أول جمل ألماني: التحية والتعريف بالنفس", []),
]


def seg_letter(key, item, first, last):
    """One teaching segment for a letter or a compound sound."""
    kind = "letter" if key in LETTERS else "sound"
    lead = [
        "نبدأ بـ %s. اسمه في الألماني %s، وصوته %s. أول كلمة: %s، يعني %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
        "الحرف اللي بعده %s. بيتقال %s، وصوته %s. مثال: %s، يعني %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
        "تعالى على %s. اسمه %s، وصوته %s. وكلمة %s معناها %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
    ][(sum(ord(c) for c in str(key)) % 3)]
    return [
        ("letter", lead, "%s — %s" % (key, item["sound"]), "letter",
         {"big": key, "heading": "صوت الحرف: " + item["sound"], "onscreen": "%s = %s" % (item["word"], item["tr"])}),
        ("target", "%s. %s." % (key, item["word"]), item["word"], "letter",
         {"big": key, "heading": "قول معايا", "onscreen": "%s — %s" % (key, item["word"]), "extra_pause": 1.0}),
        ("target", "%s … %s." % (item["word"], " · ".join(item["more"])),
         " · ".join([item["word"]] + item["more"]), "board", {"extra_pause": 1.5}),
        ("narration", "خد بالك هنا: %s." % item["note"], "خد بالك", "board"),
    ]


def build(spec_num, title, items):
    blocks = []
    prev = "الدرس اللي فات"
    blocks.append(("title",
                   "أهلاً بيك في الدرس رقم %d. النهاردة هنكمل طريق النطق الألماني، وهناخد %d حاجات جديدة، "
                   "وكل واحدة هنجربها بالصوت ونكررها. قبل ما نبدأ، مراجعة سريعة على %s." % (spec_num, len(items) or 6, prev),
                   "الدرس %d: %s" % (spec_num, title), "title", {"sub": "A1.1 · النطق"}))

    if not items:
        return blocks, title

    # ---- teaching segments
    for i, key in enumerate(items):
        item = LETTERS.get(key) or SOUNDS.get(key)
        if not item:
            continue
        blocks.extend(seg_letter(key, item, i == 0, i == len(items) - 1))

    # ---- word list
    words = [{"word": (LETTERS.get(k) or SOUNDS.get(k))["word"],
              "tr": (LETTERS.get(k) or SOUNDS.get(k))["tr"]} for k in items if (LETTERS.get(k) or SOUNDS.get(k))]
    words = words[:6]
    if words:
        blocks.append(("wordlist",
                       "تعالى نلم الكلمات اللي خدناها في قايمة واحدة. هقرا كل كلمة، وأسيبك تكرر ورايا.",
                       "كلمات الدرس", "wordlist", {"rows": words}))
        half = max(1, len(words) // 2)
        blocks.append(("target", " · ".join(w["word"] for w in words[:half]),
                       " · ".join(w["word"] for w in words[:half]), "wordlist",
                       {"rows": words[:half], "extra_pause": 2.0}))
        blocks.append(("target", " · ".join(w["word"] for w in words[half:]),
                       " · ".join(w["word"] for w in words[half:]), "wordlist",
                       {"rows": words[half:], "extra_pause": 2.0}))

    # ---- quiz
    for q, key in enumerate(items[:3]):
        item = LETTERS.get(key) or SOUNDS.get(key)
        if not item:
            continue
        blocks.append(("quiz", "سؤال رقم %d: كلمة %s معناها إيه؟" % (q + 1, item["word"]),
                       "%s = ؟" % item["word"], "quiz",
                       {"options": [item["tr"], "كلمة تانية", "مش عارف"]}))
        blocks.append(("narration", "الإجابة الصح: %s. وكلمة %s بتتنطق %s." % (item["tr"], item["word"], item["word"]),
                       "الإجابة: " + item["tr"]))

    # ---- recap + homework + bridge
    blocks.append(("narration",
                   "خلينا نلخص. النهاردة خدنا %s. القاعدة اللي لازم تفتكرها: %s. "
                   "ولو نسيت حاجة، ارجع للدقيقة اللي شرحناها فيها، مش للدرس كله." % (
                       " و".join(items), (LETTERS.get(items[0]) or SOUNDS.get(items[0]))["note"]),
                   "التلخيص"))
    blocks.append(("narration",
                   "واجبك: اكتب الكلمات الست في ورقة، واقرا كل واحدة عشر مرات بصوت عالي، "
                   "وسجل نفسك بالموبايل واسمع التسجيل. التسجيل هو أسرع مدرس مجاني عندك.",
                   "واجبك"))
    blocks.append(("narration",
                   "في الدرس الجاي هنكمل من غير ما نرجع لورا. لو الدرس ده فادك، كمّل، "
                   "لأن كل صوت هتظبطه هيفتح لك عشرين كلمة جديدة تقراها لوحدك.",
                   "الدرس الجاي", "title", {"sub": "إلى اللقاء"}))
    return blocks, title


def to_lesson(num, title, blocks):
    lid = "a11-%03d" % num
    out = {"id": lid, "title": title}
    out.update(LANG)
    out["blocks"] = []
    for i, b in enumerate(blocks, 1):
        blk = {"n": i, "speaker": b[0], "text": b[1], "onscreen": b[2], "card": b[3] if len(b) > 3 else "board"}
        if len(b) > 4 and isinstance(b[4], dict):
            blk.update(b[4])
        out["blocks"].append(blk)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--from", dest="start", type=int, default=4)
    ap.add_argument("--to", dest="end", type=int, default=10)
    args = ap.parse_args()
    outdir = os.path.join(ROOT, "lessons", "de", "A1.1")
    os.makedirs(outdir, exist_ok=True)
    for num, title, items in LESSONS:
        if not (args.start <= num <= args.end):
            continue
        path = os.path.join(outdir, "a11-%03d.json" % num)
        if os.path.exists(path) and not args.force:
            print("skip (exists)", path)
            continue
        blocks, title = build(num, title, items)
        obj = to_lesson(num, title, blocks)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1)
        print("wrote", path, len(obj["blocks"]), "blocks",
              sum(len(b["text"]) for b in obj["blocks"]), "chars")


if __name__ == "__main__":
    main()
