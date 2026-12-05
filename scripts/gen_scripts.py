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


NAMES = {
    "A": "آه", "B": "بيه", "C": "تسيه", "D": "ديه", "E": "إيه", "F": "إف",
    "G": "جيه", "H": "ها", "I": "إي", "J": "يوت", "K": "كا", "L": "إل",
    "M": "إم", "N": "إن", "O": "أو", "P": "بيه", "Q": "كو", "R": "إر",
    "S": "إس", "T": "تيه", "U": "أو", "V": "فاو", "W": "فيه", "X": "إكس",
    "Y": "إبسيلون", "Z": "تسيت", "Ä": "آه أوملاوت", "Ö": "أو أوملاوت",
    "Ü": "أو أوملاوت", "ß": "إس تسيت",
}

COUNT = {3: "تلات", 4: "أربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "تمن",
         9: "تسع", 10: "عشر", 11: "إحداشر", 12: "اتناشر"}

WORDS9 = [
    ("Schule", "مدرسة", "شو · له",
     "الـ SCH في أول الكلمة بتتنطق ش، والـ LE في الآخر خفيفة زي له"),
    ("Wasser", "مية", "ڤا · سر",
     "الـ W بتتنطق ڤ، والـ SS في الوسط بتخلي الحرف اللي قبلها قصير"),
    ("Brötchen", "عيش صغير", "بروت · خن",
     "الـ Ö شفايفك مستديرة زي الأو، والـ CHEN في الآخر بتتنطق خن خفيفة"),
    ("Krankenhaus", "مستشفى", "كران · كن · هاوس",
     "كلمة مركبة: Kranken يعني مرضى، وHaus يعني بيت، فمعناها بيت المرضى"),
    ("Flughafen", "مطار", "فلوغ · ها · فن",
     "الـ H في النص بتفصل بين المقطعين، متوصلهمش"),
    ("Straßenbahn", "ترام", "شترا · سن · بان",
     "الـ ß بتتنطق س قوية، والكلمة مركبة: Straße شارع وBahn خط"),
    ("Entschuldigung", "آسف / لو سمحت", "إنت · شول · دي · غونغ",
     "أطول كلمة في الدرس. الـ SCH في النص ش، والـ G في الآخر خفيفة زي ng"),
    ("Bahnhof", "محطة القطر", "بان · هوف",
     "كلمة مركبة: Bahn قطر وHof ساحة. الـ H في النص بتتفصل، والـ F في الآخر خفيفة"),
    ("Apotheke", "صيدلية", "آ · بو · تيه · كه",
     "الـ PH في النص بتتنطق ف، والـ E في الآخر خفيفة زي كه"),
    ("Freund", "صاحب", "فرويند",
     "الـ EU بتتنطق أوي، والـ D في الآخر بتتحول لت: فروينت"),
]

SENT10 = [
    ("Guten Tag", "نهارك سعيد", "تحية رسمية تنفع في أي وقت بالنهار، في الشغل أو في المحل"),
    ("Guten Morgen", "صباح الخير", "بتتقال من الصبح لحد حوالي الساعة عشر"),
    ("Wie heißt du?", "اسمك إيه؟", "سؤال مباشر لشخص في سنك أو أصغر. لو رسمي بتقول Wie heißen Sie?"),
    ("Ich heiße …", "اسمي …", "بتحط اسمك مكان النقط: Ich heiße Ahmed"),
    ("Ich komme aus Ägypten", "أنا من مصر", "aus معناها من. Ägypten هي مصر"),
    ("Wie geht's?", "إزيك؟", "اختصار Wie geht es dir. الرد الشائع: Danke, gut"),
    ("Auf Wiedersehen", "مع السلامة", "الوداع الرسمي. بين الأصحاب بيقولوا Tschüss"),
    ("Woher kommst du?", "أنت منين؟", "بترد عليها بـ Ich komme aus … وتحط البلد"),
    ("Danke, gut", "شكراً، كويس", "الرد المعتاد على Wie geht's. لو مش كويس بتقول Nicht so gut"),
    ("Tschüss", "سلام", "وداع خفيف بين الأصحاب، مش في الشغل الرسمي"),
]


def de_sentence(text):
    """Add a full stop unless the phrase already ends in punctuation."""
    t = text.rstrip()
    return t if t[-1:] in "?!.…" else t + "."


def spell(word):
    """Letter names for a German word, for the spelling drill."""
    return " · ".join(NAMES.get(c.upper(), c.upper()) for c in word)


def seg_letter(key, item, first, last):
    """Six blocks of real teaching for one letter or compound sound."""
    kind = "letter" if key in LETTERS else "sound"
    lead = [
        "نبدأ بـ %s. اسمه في الألماني %s، وصوته %s. أول كلمة: %s، يعني %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
        "الحرف اللي بعده %s. بيتقال %s، وصوته %s. مثال: %s، يعني %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
        "تعالى على %s. اسمه %s، وصوته %s. وكلمة %s معناها %s." % (key, item["name"], item["sound"], item["word"], item["tr"]),
    ][0 if first else (1 if last else 2)]
    big = "%s %s" % (key, key.lower()) if len(key) == 1 else key
    blocks = [
        ("letter", lead, "%s — %s" % (key, item["sound"]), "letter",
         {"big": big, "heading": "صوت الحرف: " + item["sound"], "onscreen": "%s = %s" % (item["word"], item["tr"])}),
        ("target", de_sentence(item["word"]), item["word"], "letter",
         {"big": big, "heading": "قول معايا", "onscreen": "%s — %s" % (item["word"], item["tr"]), "extra_pause": 1.5}),
        ("target", "%s … %s." % (item["word"], " · ".join(item["more"])),
         " · ".join([item["word"]] + item["more"]), "board", {"extra_pause": 2.0}),
        ("narration", "خد بالك هنا: %s." % item["note"], "خد بالك", "board"),
        ("target", spell(item["word"]) + " … " + item["word"] + ".",
         "%s → %s" % (" · ".join(c.upper() for c in item["word"] if c.isalpha()), item["word"]),
         "board", {"extra_pause": 2.0}),
        ("narration",
         "%s فيها %s حروف. أول حرف %s، وبعده %s. اسمع التهجية، وبعدين هجّيها لوحدك بصوت عالي." % (
             item["word"], COUNT.get(len(item["word"]), str(len(item["word"]))),
             NAMES.get(item["word"][0].upper(), item["word"][0]),
             " و".join(NAMES.get(c.upper(), c.upper()) for c in item["word"][1:] if c.isalpha())),
         "تهجّي بنفسك", "board"),
    ]
    return blocks


def tail_blocks(items_txt, rule, words6):
    """Recap, homework and the bridge to the next lesson."""
    return [
        ("narration",
         "خلينا نلخص. النهاردة خدنا %s. القاعدة اللي لازم تفتكرها: %s. "
         "ولو نسيت حاجة، ارجع للدقيقة اللي شرحناها فيها، مش للدرس كله." % (items_txt, rule),
         "التلخيص", "board"),
        ("narration",
         "واجبك: اكتب %s في ورقة، واقرا كل واحدة عشر مرات بصوت عالي، "
         "وسجل نفسك بالموبايل واسمع التسجيل. التسجيل هو أسرع مدرس مجاني عندك." % words6,
         "واجبك", "board"),
        ("narration",
         "في الدرس الجاي هنكمل من غير ما نرجع لورا. لو الدرس ده فادك، كمّل، "
         "لأن كل صوت هتظبطه هيفتح لك عشرين كلمة جديدة تقراها لوحدك.",
         "الدرس الجاي", "title", {"sub": "إلى اللقاء"}),
    ]


def quiz_blocks(pairs):
    """Five questions: word to meaning, wrong options taken from the other items."""
    out = []
    trs = [p[1] for p in pairs]
    for q, p in enumerate(pairs[:5]):
        word, tr = p[0], p[1]
        why = p[2] if len(p) > 2 else ""
        wrong = [t for t in trs if t != tr][:2]
        while len(wrong) < 2:
            wrong.append("كلمة تانية")
        out.append(("quiz", "سؤال رقم %d: كلمة %s معناها إيه؟" % (q + 1, word),
                    "%s = ؟" % word, "quiz", {"options": [tr] + wrong}))
        out.append(("narration", ("الإجابة الصح: %s. %s" % (tr, why)).strip(),
                    "الإجابة: " + tr, "board"))
    return out


def quiz_reverse(pairs):
    """Lesson 10: the Arabic meaning is asked, the German phrase is the answer."""
    out = []
    des = [p[0] for p in pairs]
    for q, (de, ar, _note) in enumerate(pairs[:5]):
        wrong = [d for d in des if d != de][:2]
        q_ar = ar.rstrip("؟? ").strip()
        out.append(("quiz", "سؤال رقم %d: إزاي تقول «%s» بالألماني؟" % (q + 1, q_ar),
                    "%s = ؟" % ar, "quiz", {"options": [de] + wrong}))
        out.append(("narration", "الإجابة: %s. قولها كاملة بصوت عالي." % de,
                    "الإجابة: " + de, "board"))
    return out


def build_letters(num, title, items):
    blocks = [("title",
               "أهلاً بيك في الدرس رقم %d. النهاردة هنكمل طريق النطق الألماني، وهناخد %d حاجات جديدة، "
               "وكل واحدة هنجربها بالصوت، ونكررها، وهنتهجّاها حرف حرف زي ما بتعمل في التليفون."
               % (num, len(items)),
               "الدرس %d: %s" % (num, title), "title", {"sub": "A1.1 · النطق"})]
    pairs = []
    for i, key in enumerate(items):
        item = LETTERS.get(key) or SOUNDS.get(key)
        if not item:
            continue
        blocks.extend(seg_letter(key, item, i == 0, i == len(items) - 1))
        pairs.append((item["word"], item["tr"], "وفيها صوت الـ %s اللي خدناه فوق." % key))

    words = [{"word": (LETTERS.get(k) or SOUNDS.get(k))["word"],
              "tr": (LETTERS.get(k) or SOUNDS.get(k))["tr"]} for k in items
             if (LETTERS.get(k) or SOUNDS.get(k))]
    words = words[:6]
    blocks.append(("wordlist",
                   "تعالى نلم الكلمات اللي خدناها في قايمة واحدة. هقرا كل كلمة، وأسيبك تكرر ورايا.",
                   "كلمات الدرس", "wordlist", {"rows": words}))
    half = max(1, len(words) // 2)
    for part in (words[:half], words[half:]):
        if not part:
            continue
        blocks.append(("target", " · ".join(w["word"] for w in part) + ".",
                       " · ".join(w["word"] for w in part), "wordlist",
                       {"rows": part, "extra_pause": 2.5}))
    for w in words[:3]:
        blocks.append(("target", "%s: %s. %s." % (w["word"], spell(w["word"]), w["word"]),
                       "%s → %s" % (w["word"], spell(w["word"])), "board", {"extra_pause": 2.5}))
    for k in items:
        if k in VOWELS:
            long_w, long_tr, short_w, short_tr, label = VOWELS[k]
            blocks.append(("target", "%s … %s … %s." % (long_w, short_w, long_w),
                           "%s · %s · %s" % (long_w, short_w, long_w), "board", {"extra_pause": 3.0}))
            blocks.append(("narration",
                           "اسمع الفرق: %s، %s طويلة، معناها %s. و%s، %s قصيرة، معناها %s. "
                           "المدة لوحدها بتغير الكلمة، فخد بالك من طول الحرف." % (
                               long_w, label.split(" مقابل ")[0], long_tr, short_w,
                               label.split(" مقابل ")[-1], short_tr),
                           "فرق المدة", "board"))
    blocks.extend(quiz_blocks(pairs))
    rule = (LETTERS.get(items[0]) or SOUNDS.get(items[0]))["note"]
    blocks.extend(tail_blocks(" و".join(items), rule, "الكلمات الست"))
    return blocks, title


def build_words(num, title, _items):
    blocks = [("title",
               "أهلاً بيك في الدرس رقم %d. لحد دلوقتي خدنا الحروف والأصوات. النهاردة بنعمل حاجة مختلفة: "
               "هناخد كلمات ألمانية حقيقية ونقراها مقطع مقطع، زي ما الطفل بيتعلم يقرا. "
               "هتقسم الكلمة الطويلة لأجزاء صغيرة، وتقرا كل جزء، وبعدين تجمعهم." % num,
               "الدرس %d: %s" % (num, title), "title", {"sub": "A1.1 · القراءة"})]
    for i, (word, tr, syl, note) in enumerate(WORDS9):
        blocks.append(("narration",
                       "الكلمة رقم %d: %s، معناها %s. الكلمة دي مقاطعها %s. "
                       "هقراها مقطع مقطع، وأنت تكرر بعدي." % (i + 1, word, tr, syl.replace(" · ", "، ")),
                       "%s = %s" % (word, tr), "board"))
        blocks.append(("target", "%s." % syl.replace(" · ", " … "),
                       syl, "board", {"extra_pause": 2.0}))
        blocks.append(("target", "%s." % word, word, "board", {"extra_pause": 1.5}))
        blocks.append(("narration", "خد بالك: %s." % note, "خد بالك", "board"))
    words = [{"word": w, "tr": t} for w, t, _, _ in WORDS9[:6]]
    blocks.append(("wordlist",
                   "قايمة كلمات الدرس. هقراها كلها مرة واحدة بسرعة طبيعية، وبعدين نرجع للصعب.",
                   "كلمات الدرس", "wordlist", {"rows": words}))
    blocks.append(("target", " · ".join(w["word"] for w in words) + ".",
                   " · ".join(w["word"] for w in words), "wordlist", {"extra_pause": 3.0}))
    blocks.extend(quiz_blocks([(w, t, "مقاطعها %s." % sy.replace(" · ", " و"))
                               for w, t, sy, _ in WORDS9]))
    blocks.extend(tail_blocks("تلات كلمات طويلة وقاعدة التقطيع", WORDS9[0][3], "كلمات الدرس"))
    return blocks, title


def build_sentences(num, title, _items):
    blocks = [("title",
               "أهلاً بيك في الدرس رقم %d. ده الدرس العاشر، وهنقفل بيه الحروف ونبدأ نتكلم. "
               "النهاردة هتتعلم تسلم على حد بالألماني وتعرفه بنفسك، سبع جمل بس، "
               "بس هتطلع بيها من الدرس وأنت قادر تبدأ محادثة حقيقية." % num,
               "الدرس %d: %s" % (num, title), "title", {"sub": "A1.1 · أول كلام"})]
    for i, (de, ar, note) in enumerate(SENT10):
        blocks.append(("narration",
                       "الجملة رقم %d: %s. معناها %s %s" % (i + 1, de, ar.rstrip("؟. ") + ("؟" if ar.rstrip().endswith("؟") else "."), note),
                       "%s = %s" % (de, ar), "board"))
        blocks.append(("target", de_sentence(de), de, "board", {"extra_pause": 1.5}))
        blocks.append(("target", de_sentence(de) + " " + de_sentence(de), de, "board", {"extra_pause": 2.0}))
    blocks.append(("narration",
                   "قبل المحادثة، قاعدة مهمة: du للشخص القريب أو في سنك أو أصغر، وSie للرسمي والكبير والغريب. "
                   "لو مش متأكد، استخدم Sie، لأن الغلط في الناحية دي بيتحس. "
                   "عشان كده Wie heißt du بين الأصحاب، وWie heißen Sie في الشغل والبنك والمطار.",
                   "du ولا Sie؟", "board"))
    blocks.append(("narration",
                   "ونفس الحكاية في الوداع: Auf Wiedersehen في أي مكان رسمي، وTschüss بين الأصحاب. "
                   "ولو حد قالك Wie geht's، الرد الجاهز Danke, gut، يعني شكراً كويس، "
                   "ولو تعبان بتقول Nicht so gut، يعني مش أوي.",
                   "الرد على إزيك", "board"))
    blocks.append(("narration",
                   "تعالى نركبهم في محادثة صغيرة. أنا هسأل، وأنت تجاوب بصوت عالي. "
                   "أنا: Guten Tag. أنت: Guten Tag. أنا: Wie heißt du? أنت: Ich heiße … "
                   "أنا: Woher kommst du? أنت: Ich komme aus Ägypten. أنا: Auf Wiedersehen.",
                   "محادثة كاملة", "board"))
    blocks.append(("target",
                   "Guten Tag. Wie heißt du? Ich heiße Ahmed. Ich komme aus Ägypten. Auf Wiedersehen.",
                   "Guten Tag · Wie heißt du? · Ich heiße … · Ich komme aus … · Auf Wiedersehen",
                   "board", {"extra_pause": 3.0}))
    blocks.extend(quiz_reverse([(de, ar, note) for de, ar, note in SENT10]))
    blocks.extend(tail_blocks("سبع جمل للتحية والتعريف بالنفس",
                              "التحية الرسمية Guten Tag تنفع في أي وقت بالنهار، وبين الأصحاب Tschüss",
                              "الجمل السبع"))
    return blocks, title


def build(spec_num, title, items):
    if items:
        return build_letters(spec_num, title, items)
    if spec_num == 9:
        return build_words(spec_num, title, items)
    return build_sentences(spec_num, title, items)


def to_lesson(num, title, blocks):
    lid = "a11-%03d" % num
    out = {"id": lid, "title": title}
    out.update(LANG)
    out["blocks"] = []
    for i, b in enumerate(blocks, 1):
        txt = str(b[1]).replace("?.", "?").replace("….", "…").replace("..", ".")
        blk = {"n": i, "speaker": b[0], "text": txt, "onscreen": b[2],
               "card": b[3] if len(b) > 3 else "board"}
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
