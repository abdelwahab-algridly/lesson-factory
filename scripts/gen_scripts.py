"""Templated script generator for the German A1.1 pronunciation curriculum.

Writes lessons/de/A1.1/a11-0NN.json. The whole A1.1 level explains in Modern
Standard Arabic (Fusha); from A1.2 upward the narration is target-language only,
so this generator is A1.1-only by design.

Every lesson keeps the same shape: welcome, one segment per item (sound, example,
repeat, common mistake, spelling drill), a word list, five quiz questions, recap,
homework and a bridge to the next lesson.
"""
import argparse
import json

from words_de import shown as de_shown, narration as de_narration
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = {"lang": "de", "level": "A1.1", "teacher": "teacher_f1",
        "voice": {"narration": "ar-SY-AmanyNeural", "target": "de-DE-TanjaNeural"},
        "duration_target_sec": 600}

PHONEMES = {'A': '/a/', 'B': '/b/', 'C': '/ts/ · /k/', 'D': '/d/', 'E': '/e/', 'F': '/f/', 'G': '/g/', 'H': '/h/', 'I': '/i/', 'J': '/j/', 'K': '/k/', 'L': '/l/', 'M': '/m/', 'N': '/n/', 'O': '/o/', 'P': '/p/', 'Q': '/k/', 'R': '/r/', 'S': '/s/', 'T': '/t/', 'U': '/u/', 'V': '/f/', 'W': '/v/', 'X': '/ks/', 'Y': '/y/', 'Z': '/ts/', 'Ä': '/e/', 'Ö': '/ø/', 'Ü': '/y/', 'ß': '/s/'}

LATIN_NAMES = {'A': 'Ah', 'B': 'Beh', 'C': 'Tseh', 'D': 'Deh', 'E': 'Eh', 'F': 'Ef', 'G': 'Geh', 'H': 'Ha', 'I': 'Ih', 'J': 'Jott', 'K': 'Kah', 'L': 'El', 'M': 'Em', 'N': 'En', 'O': 'Oh', 'P': 'Peh', 'Q': 'Kuh', 'R': 'Err', 'S': 'Es', 'T': 'Teh', 'U': 'Uh', 'V': 'Vau', 'W': 'Weh', 'X': 'Iks', 'Y': 'Ypsilon', 'Z': 'Zett', 'Ä': 'Äh', 'Ö': 'Öh', 'Ü': 'Üh', 'ß': 'Es-zett'}

MORE_TR = {'name': 'اسم', 'mann': 'رجل', 'bitte': 'من فضلك', 'ball': 'كرة', 'celsius': 'مئوية', 'circa': 'حوالي', 'du': 'أنت', 'dir': 'لك', 'bett': 'سرير', 'beet': 'حوض نباتات', 'frau': 'امرأة', 'frei': 'حر', 'gut': 'جيد', 'gehen': 'يمشي', 'hund': 'كلب', 'haben': 'يملك', 'kino': 'سينما', 'fisch': 'سمكة', 'jahr': 'سنة', 'jung': 'شاب', 'kind': 'طفل', 'kaffee': 'قهوة', 'liebe': 'حب', 'lila': 'بنفسجي', 'milch': 'حليب', 'mutter': 'أم', 'neun': 'تسعة', 'nicht': 'ليس', 'sohn': 'ابن', 'sonne': 'شمس', 'pilz': 'فطر', 'plan': 'خطة', 'quark': 'جبن طازج', 'qualität': 'جودة', 'rad': 'عجلة', 'reise': 'رحلة', 'haus': 'بيت', 'sagen': 'يقول', 'tisch': 'طاولة', 'tante': 'خالة', 'uhr': 'ساعة', 'vier': 'أربعة', 'vogel': 'طائر', 'wein': 'نبيذ', 'warm': 'دافئ', 'text': 'نص', 'box': 'صندوق', 'typ': 'نوع', 'system': 'نظام', 'zeit': 'وقت', 'zug': 'قطار', 'bär': 'دب', 'spät': 'متأخر', 'schön': 'جميل', 'könig': 'ملك', 'für': 'من أجل', 'müde': 'متعب', 'heißen': 'يُسمى', 'groß': 'كبير', 'ich': 'أنا', 'nacht': 'ليل', 'mein': 'خاصتي', 'bier': 'بيرة', 'baum': 'شجرة', 'häuser': 'بيوت', 'straße': 'شارع', 'sport': 'رياضة', 'spiel': 'لعبة', 'packen': 'يحزم', 'brücke': 'جسر', 'kopf': 'رأس', 'pflanze': 'نبات', 'deutsch': 'الألمانية', 'matsch': 'طين', 'singen': 'يغني', 'lange': 'طويلاً', 'apfel': 'تفاحة'}


LETTERS = {
    "A": dict(name="آه", sound="آه مفتوحة", word="Apfel", tr="تفاحة", more=["Name", "Mann"],
              note="للحرف A مدتان، طويلة كما في Name وقصيرة كما في Mann، والمدة تغيّر المعنى"),
    "B": dict(name="بيه", sound="ب", word="Buch", tr="كتاب", more=["bitte", "Ball"],
              note="الحرف B في آخر الكلمة يتحول إلى پ، فكلمة halb تُنطق halp"),
    "C": dict(name="تسيه", sound="تس أو كاف", word="Computer", tr="حاسوب", more=["Celsius", "circa"],
              note="الحرف C منفرداً نادر، فقبل A وO وU يُنطق كاف، وقبل E وI يُنطق تس"),
    "D": dict(name="ديه", sound="د", word="Danke", tr="شكراً", more=["du", "dir"],
              note="الحرف D في آخر الكلمة يتحول إلى ت، فكلمة Kind تُنطق Kint"),
    "E": dict(name="إيه", sound="إ مفتوحة", word="Elefant", tr="فيل", more=["Bett", "Beet"],
              note="للحرف E ثلاث حالات: طويلة كما في Beet، وقصيرة كما في Bett، وخفيفة في الآخر كما في bitte"),
    "F": dict(name="إف", sound="ف", word="Fisch", tr="سمكة", more=["Frau", "frei"],
              note="الحرف V أيضاً يُنطق ف، فكلمة Vater تُنطق Fater لا ڤاتر"),
    "G": dict(name="جيه", sound="ج", word="Garten", tr="حديقة", more=["gut", "gehen"],
              note="الحرف G في آخر الكلمة يخف إلى صوت قريب من الخاء، فكلمة Tag تُنطق Tach"),
    "H": dict(name="ها", sound="ه", word="Haus", tr="بيت", more=["Hund", "haben"],
              note="الحرف H بعد حرف متحرك لا يُنطق، ويطيل الحركة، كما في Zahl"),
    "I": dict(name="إي", sound="إ", word="ist", tr="هو", more=["Kino", "Fisch"],
              note="الحرف I ليس آي كما في الإنجليزية، بل إ قصيرة أو طويلة"),
    "J": dict(name="يوت", sound="ي", word="Ja", tr="نعم", more=["Jahr", "jung"],
              note="الحرف J يُنطق ي لا ج، فكلمة Jahr تُنطق يار"),
    "K": dict(name="كا", sound="ك", word="Katze", tr="قطة", more=["Kind", "Kaffee"],
              note="أخرج الكاف من سقف الحلق، فالألمانية تفرّق بينها وبين الكاف العادية"),
    "L": dict(name="إل", sound="ل", word="Lampe", tr="مصباح", more=["Liebe", "lila"],
              note="اللام الألمانية أغمق من العربية؛ طرف اللسان على سقف الحلق خلف الأسنان"),
    "M": dict(name="إم", sound="م", word="Mann", tr="رجل", more=["Milch", "Mutter"],
              note="الحرف M كالعربية تماماً، لكن أطبق الشفتين كاملاً"),
    "N": dict(name="إن", sound="ن", word="Name", tr="اسم", more=["neun", "nicht"],
              note="الحرف N خفيف، ومخرجه من طرف اللسان مع خروج الهواء من الأنف"),
    "O": dict(name="أو", sound="أو", word="Obst", tr="فاكهة", more=["Sohn", "Sonne"],
              note="الحرف O طويل كما في Sohn وقصير كما في Sonne، والفم مستدير"),
    "P": dict(name="بيه", sound="پ", word="Papier", tr="ورق", more=["Pilz", "Plan"],
              note="الحرف P يختلف عن B، ففي P يخرج نفس هواء وفي B لا"),
    "Q": dict(name="كو", sound="كڤ", word="Quelle", tr="مصدر", more=["Quark", "Qualität"],
              note="الحرف Q يأتي دائماً مع U، ويُنطق كڤ، مثل Quelle = كڤيله"),
    "R": dict(name="إر", sound="ر", word="Rot", tr="أحمر", more=["Rad", "Reise"],
              note="الراء الألمانية من الحلق، قريبة من الغين الخفيفة في أول الكلمة"),
    "S": dict(name="إس", sound="ز في الأول، س في الآخر", word="Sonne", tr="شمس", more=["Haus", "sagen"],
              note="الحرف S في أول الكلمة قبل متحرك يُنطق ز، وفي آخر الكلمة س"),
    "T": dict(name="تيه", sound="ت", word="Tag", tr="يوم", more=["Tisch", "Tante"],
              note="الحرف T كالعربية، ولا تخلطه بالحرف D"),
    "U": dict(name="أو", sound="أو مضمومة", word="Uhr", tr="ساعة", more=["Mutter", "gut"],
              note="الحرف U طويل كما في Uhr وقصير كما في Mutter، والشفتان مستديرتان"),
    "V": dict(name="فاو", sound="ف", word="Vater", tr="أب", more=["vier", "Vogel"],
              note="الحرف V يُنطق ف غالباً، وفي كلمات أجنبية فقط يُنطق ڤ"),
    "W": dict(name="فيه", sound="ڤ", word="Wasser", tr="ماء", more=["Wein", "warm"],
              note="الحرف W يُنطق ڤ لا و. Wasser = ڤاسر"),
    "X": dict(name="إكس", sound="كس", word="Taxi", tr="سيارة أجرة", more=["Text", "Box"],
              note="الحرف X يُنطق كس، ويأتي في وسط الكلمة أو آخرها"),
    "Y": dict(name="إبسيلون", sound="إبسيلون", word="Yoga", tr="يوغا", more=["Typ", "System"],
              note="الحرف Y في الكلمات الأجنبية يُنطق ي، وفي كلمات يونانية يُنطق إ"),
    "Z": dict(name="تسيت", sound="تس", word="Zahl", tr="رقم", more=["Zeit", "Zug"],
              note="الحرف Z يُنطق تس لا ز، مثل Zahl = تسال"),
    "Ä": dict(name="آه أوملاوت", sound="إيه مفتوحة", word="Äpfel", tr="تفاح", more=["Bär", "spät"],
              note="الحرف Ä قريب من الفتحة المائلة؛ كإيه لكن الفم أوسع"),
    "Ö": dict(name="أو أوملاوت", sound="أو بشفتين مستديرتين", word="Öl", tr="زيت", more=["schön", "König"],
              note="الحرف Ö غير موجود في العربية، فانطق إيه مع تدوير الشفتين"),
    "Ü": dict(name="أو أوملاوت", sound="إي بشفتين مستديرتين", word="Übung", tr="تمرين", more=["für", "müde"],
              note="الحرف Ü يُنطق كإي مع تدوير الشفتين كما في الصفير"),
    "ß": dict(name="إس تسيت", sound="س", word="Straße", tr="شارع", more=["heißen", "groß"],
              note="الحرف ß يُنطق س عادية، ويُطال الحرف الذي قبله"),
}

SOUNDS = {
    "SCH": dict(name="إس تسيه ها", sound="ش", word="Schule", tr="مدرسة", more=["schön", "Fisch"],
                note="ثلاثة حروف وصوت واحد هو ش"),
    "CH": dict(name="تسيه ها", sound="خ أو ش خفيفة", word="Buch", tr="كتاب", more=["ich", "Nacht"],
               note="بعد A وO وU يُنطق خ، وبعد I وE يُنطق ش خفيفة"),
    "EI": dict(name="إيه إي", sound="آي", word="ein", tr="واحد", more=["Wein", "mein"],
               note="الحرفان EI يُنطقان آي، عكس IE الذي يُنطق إي طويلة"),
    "IE": dict(name="إي إي", sound="إي طويلة", word="Liebe", tr="حب", more=["vier", "Bier"],
               note="الحرفان IE يُنطقان إي طويلة، وهذا أشهر خطأ للمبتدئ"),
    "AU": dict(name="آه أو", sound="آو", word="Haus", tr="بيت", more=["Baum", "Frau"],
               note="الحرفان AU يُنطقان آو، صوت واحد لا حرفان"),
    "EU": dict(name="إيه أو", sound="أوي", word="neu", tr="جديد", more=["neun", "Häuser"],
               note="EU وÄU كلاهما يُنطق أوي"),
    "ST": dict(name="إس تيه", sound="شت في أول الكلمة", word="Stadt", tr="مدينة", more=["Straße", "Sport"],
               note="في أول الكلمة يُنطق شت، وفي الوسط ست كما في Fenster"),
    "SP": dict(name="إس بيه", sound="شب في أول الكلمة", word="Sport", tr="رياضة", more=["Spiel", "spät"],
               note="في أول الكلمة يُنطق شب، وفي الوسط سب كما في Wespe"),
    "CK": dict(name="تسيه كا", sound="ك", word="Zucker", tr="سكر", more=["packen", "Brücke"],
               note="الحرفان CK يُنطقان ك، ويقصران الحركة قبلهما"),
    "PF": dict(name="بيه إف", sound="پف", word="Pferd", tr="حصان", more=["Kopf", "Pflanze"],
               note="PF صوت واحد، پ ثم ف من دون فاصل"),
    "TSCH": dict(name="تيه إس تسيه ها", sound="تش", word="Tschüss", tr="سلام", more=["Deutsch", "Matsch"],
                 note="TSCH يُنطق تش كما في العربية"),
    "NG": dict(name="إن جيه", sound="نغ خفيفة", word="Junge", tr="ولد", more=["singen", "lange"],
               note="NG صوت واحد يخرج من الأنف، ولا تنطق الجيم بعده"),
}

VOWELS = {
    "A": ("Staat", "دولة", "Stadt", "مدينة", "آه طويلة مقابل آه قصيرة"),
    "E": ("Beet", "حوض زرع", "Bett", "سرير", "إيه طويلة مقابل إيه قصيرة"),
    "I": ("Miete", "إيجار", "Mitte", "وسط", "إي طويلة مقابل إ قصيرة"),
    "O": ("Sohn", "ابن", "Sonne", "شمس", "أو طويلة مقابل أو قصيرة"),
    "U": ("Uhr", "ساعة", "Mutter", "أم", "أو طويلة مقابل أو قصيرة"),
}

GER_NUM = {4: "vier", 5: "fünf", 6: "sechs", 7: "sieben", 8: "acht", 9: "neun",
           10: "zehn", 11: "elf", 12: "zwölf"}

COUNT = {3: "ثلاثة", 4: "أربعة", 5: "خمسة", 6: "ستة", 7: "سبعة", 8: "ثمانية",
         9: "تسعة", 10: "عشرة", 11: "أحد عشر", 12: "اثنا عشر"}

WORDS9 = [
    ("Schule", "مدرسة", "Schu · le", "شو · له",
     "الحرفان SCH في أول الكلمة يُنطقان ش، والمقطع LE في الآخر خفيف"),
    ("Wasser", "ماء", "Was · ser", "ڤا · سر",
     "الحرف W يُنطق ڤ، والحرفان SS في الوسط يقصران الحركة قبلهما"),
    ("Brötchen", "خبز صغير", "Bröt · chen", "بروت · خن",
     "الحرف Ö بشفتين مستديرتين، والحروف CHEN في الآخر تُنطق خن خفيفة"),
    ("Krankenhaus", "مستشفى", "Kran · ken · haus", "كران · كن · هاوس",
     "كلمة مركبة من Kranken بمعنى مرضى وHaus بمعنى بيت، فمعناها بيت المرضى"),
    ("Flughafen", "مطار", "Flug · ha · fen", "فلوغ · ها · فن",
     "الحرف H في الوسط يفصل المقطعين، فلا تصلهما"),
    ("Straßenbahn", "ترام", "Stra · ßen · bahn", "شترا · سن · بان",
     "الحرف ß يُنطق س قوية، والكلمة مركبة من Straße أي شارع وBahn أي خط"),
    ("Bahnhof", "محطة القطار", "Bahn · hof", "بان · هوف",
     "كلمة مركبة من Bahn قطار وHof ساحة، والحرف H في الوسط يفصل المقطعين"),
    ("Apotheke", "صيدلية", "Apo · the · ke", "آ · بو · تيه · كه",
     "الحرفان PH في الوسط يُنطقان ف، والحرف E في الآخر خفيف"),
    ("Entschuldigung", "عذراً / من فضلك", "Ent · schul · di · gung", "إنت · شول · دي · غونغ",
     "أطول كلمة في الدرس. الحروف SCH في الوسط تُنطق ش، والحرف G في الآخر خفيف"),
    ("Freund", "صديق", "Freund", "فرويند",
     "الحرفان EU يُنطقان أوي، والحرف D في الآخر يتحول إلى ت: فروينت"),
]

SENT10 = [
    ("Guten Tag", "طاب نهارك", "تحية رسمية تصلح في أي وقت من النهار، في العمل أو في المتجر"),
    ("Guten Morgen", "صباح الخير", "تُقال من الصباح إلى نحو الساعة العاشرة"),
    ("Wie heißt du?", "ما اسمك؟", "سؤال مباشر لمن في سنك أو أصغر. وللرسمي: Wie heißen Sie?"),
    ("Ich heiße …", "اسمي …", "تضع اسمك مكان النقاط: Ich heiße Ahmed"),
    ("Woher kommst du?", "من أين أنت؟", "تجيبه بـ Ich komme aus … ثم تذكر البلد"),
    ("Ich komme aus Ägypten", "أنا من مصر", "aus بمعنى من، وÄgypten هي مصر"),
    ("Wie geht's?", "كيف حالك؟", "اختصار Wie geht es dir. والرد الشائع: Danke, gut"),
    ("Danke, gut", "شكراً، بخير", "الرد المعتاد على Wie geht's، وإن لم تكن بخير: Nicht so gut"),
    ("Auf Wiedersehen", "إلى اللقاء", "الوداع الرسمي. وبين الأصدقاء يقولون Tschüss"),
    ("Tschüss", "سلام", "وداع خفيف بين الأصدقاء، لا يُستعمل في العمل الرسمي"),
]

NAMES = {
    "A": "آه", "B": "بيه", "C": "تسيه", "D": "ديه", "E": "إيه", "F": "إف",
    "G": "جيه", "H": "ها", "I": "إي", "J": "يوت", "K": "كا", "L": "إل",
    "M": "إم", "N": "إن", "O": "أو", "P": "بيه", "Q": "كو", "R": "إر",
    "S": "إس", "T": "تيه", "U": "أو", "V": "فاو", "W": "فيه", "X": "إكس",
    "Y": "إبسيلون", "Z": "تسيت", "Ä": "آه أوملاوت", "Ö": "أو أوملاوت",
    "Ü": "أو أوملاوت", "ß": "إس تسيت",
}

_ALPHA = [list(LETTERS.keys())[i:i + 5] for i in range(0, len(LETTERS), 5)]
LESSONS = []
for _i, _g in enumerate(_ALPHA, start=1):
    LESSONS.append((_i, "أصوات الحروف وأسماؤها: " + " · ".join(_g), _g))
# the sound lessons follow the letter videos, so their numbers shift with the
# letter grouping instead of being hardcoded
_S0 = len(_ALPHA) + 1
LESSONS += [
    (_S0, "الأصوات المتحركة القصيرة: a e i o u ä ö ü", ["A", "E", "I", "O", "U", "Ä", "Ö", "Ü"]),
    (_S0 + 1, "الأصوات المتحركة الطويلة: aa ee ie oo uh", ["A", "E", "I", "O", "U"]),
    (_S0 + 2, "الأصوات المتحركة المركبة: ei ai eu äu au", ["EI", "IE", "AU", "EU"]),
    (_S0 + 3, "الأصوات الساكنة: sch s z ß", ["SCH", "S", "Z"]),
    (_S0 + 4, "الصوتان ch و h", ["CH", "H"]),
    (_S0 + 5, "الأصوات الساكنة المركبة: sp st pf ts qu ng nk", ["ST", "SP", "CK", "PF", "TSCH", "NG"]),
    (_S0 + 6, "الأصوات الساكنة: p v w j", ["P", "V", "W", "J"]),
    (_S0 + 7, "الصوتان r و l", ["R", "L"]),
    (_S0 + 8, "السكون في آخر الكلمة", ["B", "D", "G"]),
    (_S0 + 9, "النبر وطول الصوت والنهايات الضعيفة", []),
    (_S0 + 10, "مراجعة وامتحان", []),
]


def de_sentence(text):
    """Add a full stop unless the phrase already ends in punctuation."""
    t = text.rstrip()
    return t if t[-1:] in "?!.…" else t + "."


def spell(word):
    """Letter names for a German word, for the spelling drill (on screen, Arabic)."""
    return " · ".join(NAMES.get(c.upper(), c.upper()) for c in word)


def spell_latin(word):
    """Same letter names in Latin script, for the German voice."""
    return ", ".join(LATIN_NAMES.get(c.upper(), c.upper()) for c in word)


def seg_letter(key, item, first, last):
    """Six blocks of real teaching for one letter or compound sound."""
    kind = "letter" if key in LETTERS else "sound"
    noun = "الحرف" if kind == "letter" else "الصوت المركب"
    lead = [
        "نبدأ ب%s %s. يُسمى في الألمانية %s، وصوته %s. أول كلمة: %s، ومعناها %s." % (noun, key, item["name"], item["sound"], item["word"], item["tr"]),
        "%s التالي %s. يُسمى %s، وصوته %s. ومثال عليه: %s، ومعناها %s." % (noun, key, item["name"], item["sound"], item["word"], item["tr"]),
        "ننتقل إلى %s %s. يُسمى %s، وصوته %s. وكلمة %s معناها %s." % (noun, key, item["name"], item["sound"], item["word"], item["tr"]),
    ][0 if first else (1 if last else 2)]
    big = "%s %s" % (key, key.lower()) if len(key) == 1 else key
    more_blocks = []
    for w in [item["word"]] + list(item["more"]):
        tr = MORE_TR.get(w.lower(), "")
        more_blocks.append(("target", "%s … %s." % (w, w),
                            "%s = %s" % (w, tr) if tr else w, "board",
                            {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
    out = [
        ("letter", lead, "%s — %s" % (key, item["sound"]), "letter",
         {"big": big, "heading": "اسم الحرف: %s · %s" % (item["name"], LATIN_NAMES.get(key, key)),
          "onscreen": "%s = %s" % (item["word"], item["tr"]), "bar": ""}),
        ("target", de_sentence(item["word"]), item["word"], "letter",
         {"big": big, "heading": "أعد بعدي", "onscreen": "%s — %s" % (item["word"], item["tr"]),
          "extra_pause": 1.5, "bar": item["tr"]}),
    ] + more_blocks + [
        ("narration", "انتبه هنا: %s." % item["note"], "انتبه", "board", {"bar": ""}),
        ("target", ", ".join(LATIN_NAMES.get(c.upper(), c.upper()) for c in item["word"] if c.isalpha())
                   + ". " + item["word"] + ". " + item["word"] + ".",
         "%s — %s" % (" · ".join(LATIN_NAMES.get(c.upper(), c.upper()) for c in item["word"] if c.isalpha()), item["word"]),
         "board", {"extra_pause": 2.0, "bar": item["tr"], "rate": "-12%"}),
        ("narration",
         "%s فيها %s أحرف. أول حرف %s، وبعده %s. استمع إلى التهجئة، ثم هجِّها بنفسك بصوت عالٍ." % (
             item["word"], COUNT.get(len(item["word"]), str(len(item["word"]))),
             NAMES.get(item["word"][0].upper(), item["word"][0]),
             " و".join(NAMES.get(c.upper(), c.upper()) for c in item["word"][1:] if c.isalpha())),
         "اُكْتُبِ الْحُرُوفَ بِنَفْسِكَ", "board", {"bar": ""}),
    ]
    return out


def tail_blocks(items_txt, rule, words_txt):
    """Recap, homework and the bridge to the next lesson."""
    return [
        ("narration",
         "لنلخص. أخذنا اليوم %s. القاعدة التي يجب أن تتذكرها: %s. "
         "وإن نسيت شيئاً فارجع إلى الدقيقة التي شرحناه فيها، لا إلى الدرس كله." % (items_txt, rule),
         "الخلاصة", "board", {"bar": "خلاصة الدرس"}),
        ("narration",
         "واجبك: اكتب %s في ورقة، واقرأ كل واحدة عشر مرات بصوت عالٍ، "
         "وسجّل نفسك بالهاتف ثم استمع إلى التسجيل. التسجيل أسرع معلم مجاني لديك." % words_txt,
         "واجبك", "board", {"bar": "الواجب"}),
        ("narration",
         "في الدرس القادم نواصل من دون أن نعود إلى الوراء. إن أفادك هذا الدرس فأكمل، "
         "فكل صوت تتقنه يفتح لك عشرين كلمة جديدة تقرأها بنفسك.",
         "الدرس القادم", "title", {"sub": "إلى اللقاء", "bar": "إلى اللقاء"}),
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
            wrong.append("كلمة أخرى")
        out.append(("quiz", "السؤال رقم %d: ما معنى كلمة %s؟" % (q + 1, word),
                    "%s = ؟" % word, "quiz", {"options": [tr] + wrong, "bar": "اختر معنى الكلمة"}))
        out.append(("narration", ("الإجابة الصحيحة: %s. %s" % (tr, why)).strip(),
                    "الإجابة: " + tr, "board", {"bar": "%s = %s" % (word, tr)}))
    return out


def quiz_reverse(pairs):
    """Lesson 10: the Arabic meaning is asked, the German phrase is the answer."""
    out = []
    des = [p[0] for p in pairs]
    for q, (de, ar, _note) in enumerate(pairs[:5]):
        wrong = [d for d in des if d != de][:2]
        q_ar = ar.rstrip("؟? ").strip()
        out.append(("quiz", "السؤال رقم %d: كيف تقول «%s» بالألمانية؟" % (q + 1, q_ar),
                    "%s = ؟" % ar, "quiz", {"options": [de] + wrong, "bar": "اختر الجملة الألمانية"}))
        out.append(("narration", "الإجابة: %s. قل الجملة كاملة بصوت عالٍ." % de,
                    "الإجابة: " + de, "board", {"bar": "%s = %s" % (de, ar)}))
    return out


def build_letters(num, title, items):
    n_txt = COUNT.get(len(items), str(len(items)))
    if num == 1:
        intro = ("أهلاً بك في أول درس في سلسلة النطق الألماني، ومعك أماني. هذا الدرس أساس كل ما بعده، "
                 "ولا يحتاج منك إلا أن تسمع وتكرر بصوت عالٍ. سنأخذ %s عناصر، نستمع إلى كل واحد منها "
                 "ونكرره، ثم نهجّيه حرفاً حرفاً كما تفعل في الهاتف." % n_txt)
    else:
        intro = ("أهلاً بك في الدرس رقم %d. نواصل اليوم طريق النطق الألماني، وسنأخذ %s عناصر جديدة، "
                 "نستمع إلى كل واحد منها ونكرره، ثم نهجّيه حرفاً حرفاً كما تفعل في الهاتف." % (num, n_txt))
    blocks = [("title", intro, "الدرس %d: %s" % (num, title), "title", {"sub": "A1.1 · النطق"})]
    pairs = []
    for i, key in enumerate(items):
        item = LETTERS.get(key) or SOUNDS.get(key)
        if not item:
            continue
        blocks.extend(seg_letter(key, item, i == 0, i == len(items) - 1))
        what = "الحرف" if key in LETTERS else "الصوت"
        pairs.append((item["word"], item["tr"], "وفيها %s %s الذي أخذناه." % (what, key)))

    words = [{"word": (LETTERS.get(k) or SOUNDS.get(k))["word"],
              "tr": (LETTERS.get(k) or SOUNDS.get(k))["tr"]} for k in items
             if (LETTERS.get(k) or SOUNDS.get(k))]
    words = words[:6]
    blocks.append(("wordlist",
                   "لنجمع الكلمات التي أخذناها في قائمة واحدة. سأقرأ كل كلمة، وأترك لك أن تكرر بعدي.",
                   "كلمات الدرس", "wordlist", {"rows": words, "bar": "كلمات الدرس"}))
    half = max(1, len(words) // 2)
    for part in (words[:half], words[half:]):
        if not part:
            continue
        blocks.append(("target", " · ".join(w["word"] for w in part) + ".",
                       " · ".join(w["word"] for w in part), "wordlist",
                       {"rows": part, "extra_pause": 2.5}))
    for w in words[:3]:
        blocks.append(("target", "%s: %s. %s. %s." % (w["word"], spell_latin(w["word"]), w["word"], w["word"]),
                       "%s — %s" % (w["word"], spell_latin(w["word"])), "board",
                       {"extra_pause": 2.5, "bar": w["tr"]}))
    for k in items:
        if k in VOWELS:
            long_w, long_tr, short_w, short_tr, label = VOWELS[k]
            blocks.append(("target", "%s … %s … %s." % (long_w, short_w, long_w),
                           "%s · %s · %s" % (long_w, short_w, long_w), "board", {"extra_pause": 3.0}))
            blocks.append(("narration",
                           "استمع إلى الفرق: %s، %s طويلة، ومعناها %s. و%s، %s قصيرة، ومعناها %s. "
                           "المدة وحدها تغيّر الكلمة، فانتبه إلى طول الحركة." % (
                               long_w, label.split(" مقابل ")[0], long_tr, short_w,
                               label.split(" مقابل ")[-1], short_tr),
                           "فرق المدة", "board"))
    for w in words[:3]:
        sent = "%s beginnt mit %s." % (w["word"], key_for_word(w["word"], items))
        blocks.append(("narration",
                       "جملة تدريب: %s ومعناها أن كلمة %s تبدأ بالصوت الذي أخذناه. استمع ثم كرر." % (sent, w["word"]),
                       sent, "board", {"bar": "كلمة %s تبدأ بحرف %s" % (w["word"], key_for_word(w["word"], items))}))
        blocks.append(("target", sent, sent, "board",
                       {"extra_pause": 2.0, "bar": "كلمة %s تبدأ بحرف %s" % (w["word"], key_for_word(w["word"], items))}))
    for w in words[3:6]:
        n = len(w["word"])
        sent = "Das Wort %s hat %s Buchstaben." % (w["word"], GER_NUM.get(n, str(n)))
        blocks.append(("narration",
                       "جملة ثانية: %s ومعناها أن عدد أحرف كلمة %s هو %s. لاحظ أننا نعد الحروف بالألمانية." % (
                           sent, w["word"], COUNT.get(n, str(n))),
                       sent, "board", {"bar": "كلمة %s تبدأ بحرف %s" % (w["word"], key_for_word(w["word"], items))}))
        blocks.append(("target", sent, sent, "board",
                       {"extra_pause": 2.0, "bar": "كلمة %s تبدأ بحرف %s" % (w["word"], key_for_word(w["word"], items))}))

    blocks.append(("narration",
                   "مراجعة سريعة قبل الأسئلة. سأقرأ الكلمات الست مرة أخرى، وأنت تكرر بعد كل كلمة.",
                   "مراجعة", "board", {"bar": "الكلمات الست"}))
    for w in words:
        blocks.append(("target", de_sentence(w["word"]), "%s — %s" % (w["word"], w["tr"]),
                       "wordlist", {"rows": [w], "extra_pause": 2.0, "bar": w["tr"]}))

    blocks.extend(quiz_blocks(pairs))
    rule = (LETTERS.get(items[0]) or SOUNDS.get(items[0]))["note"]
    blocks.extend(tail_blocks(" و".join(items), rule, "الكلمات الست"))
    return blocks, title


def key_for_word(word, items):
    """The lesson item a practice word belongs to."""
    for k in items:
        it = LETTERS.get(k) or SOUNDS.get(k)
        if it and it["word"] == word:
            return k
    return items[0]


def build_words(num, title, _items):
    blocks = [("title",
               "أهلاً بك في الدرس رقم %d. أخذنا حتى الآن الحروف والأصوات. "
               "اليوم نعمل شيئاً مختلفاً: نأخذ كلمات ألمانية حقيقية ونقرأها مقطعاً مقطعاً، "
               "كما يتعلم الطفل القراءة. تقسم الكلمة الطويلة إلى أجزاء صغيرة، وتقرأ كل جزء، ثم تجمعها." % num,
               title, "title", {"sub": "الدرس %d · A1.1" % num, "bar": "الدرس %d" % num})]
    for i, (word, tr, syl, syl_ar, note) in enumerate(WORDS9):
        blocks.append(("narration",
                       "الكلمة رقم %d: %s، ومعناها %s. مقاطعها %s. "
                       "سأقرأها مقطعاً مقطعاً، وكرر بعدي." % (i + 1, word, tr, syl_ar.replace(" · ", "، ")),
                       "%s = %s" % (word, tr), "board", {"bar": tr}))
        blocks.append(("target", de_sentence(syl.replace(" · ", " … ")),
                       syl, "board", {"extra_pause": 2.0, "bar": "مقاطع الكلمة"}))
        blocks.append(("target", de_sentence(word), word, "board", {"extra_pause": 1.5, "bar": tr}))
        blocks.append(("narration", "انتبه: %s." % note, "انتبه", "board", {"bar": word}))
    words = [{"word": w, "tr": t} for w, t, _, _, _ in WORDS9[:6]]
    blocks.append(("wordlist",
                   "قائمة كلمات الدرس. سأقرؤها كلها مرة واحدة بسرعة طبيعية، ثم نعود إلى الصعب.",
                   "كلمات الدرس", "wordlist", {"rows": words, "bar": "كلمات الدرس"}))
    blocks.append(("target", " · ".join(w["word"] for w in words) + ".",
                   " · ".join(w["word"] for w in words), "wordlist", {"extra_pause": 3.0}))
    for w, t, sy, _sy_ar, _n in WORDS9[:4]:
        sil = len(sy.split(" · "))
        sent = "Das Wort %s hat %s Silben." % (w, GER_NUM.get(sil, str(sil)))
        blocks.append(("narration",
                       "جملة تدريب: %s ومعناها أن كلمة %s فيها %s مقاطع. استمع ثم كرر." % (
                           sent, w, COUNT.get(sil, str(sil))),
                       sent, "board", {"bar": "عدد مقاطع كلمة %s هو %s" % (w, COUNT.get(sil, str(sil)))}))
        blocks.append(("target", sent, sent, "board",
                       {"extra_pause": 2.0, "bar": "عدد مقاطع كلمة %s هو %s" % (w, COUNT.get(sil, str(sil)))}))
    blocks.append(("narration",
                   "مراجعة أخيرة قبل الأسئلة: سأقرأ كلمات الدرس مرة أخرى واحدة واحدة، وتكرر بعد كل كلمة.",
                   "مراجعة", "board", {"bar": "الكلمات الست"}))
    for w in words:
        blocks.append(("target", de_sentence(w["word"]), "%s — %s" % (w["word"], w["tr"]),
                       "wordlist", {"rows": [w], "extra_pause": 2.0, "bar": w["tr"]}))
    blocks.extend(quiz_blocks([(w, t, "مقاطعها %s." % sy_ar.replace(" · ", " و"))
                               for w, t, _sy, sy_ar, _n in WORDS9]))
    blocks.extend(tail_blocks("كلمات كاملة وقاعدة التقطيع", WORDS9[0][4], "كلمات الدرس"))
    return blocks, title


def build_sentences(num, title, _items):
    blocks = [("title",
               "أهلاً بك في الدرس رقم %d. هذا هو الدرس العاشر، ونختم به الحروف ونبدأ الكلام. "
               "ستتعلم اليوم أن تحيّي أحداً بالألمانية وتعرّفه بنفسك، %s جمل فقط، "
               "لكنك تخرج بها من الدرس قادراً على بدء محادثة حقيقية." % (num, COUNT.get(len(SENT10), str(len(SENT10)))),
               title, "title", {"sub": "الدرس %d · A1.1" % num, "bar": "الدرس %d" % num})]
    for i, (de, ar, note) in enumerate(SENT10):
        blocks.append(("narration",
                       "الجملة رقم %d: %s. معناها %s %s" % (
                           i + 1, de, ar.rstrip("؟. ") + ("؟" if ar.rstrip().endswith("؟") else "."), note),
                       "%s = %s" % (de, ar), "board", {"bar": ar}))
        blocks.append(("target", de_sentence(de), de, "board", {"extra_pause": 1.5, "bar": ar}))
        blocks.append(("target", de_sentence(de) + " " + de_sentence(de), de, "board",
                       {"extra_pause": 2.0, "bar": ar}))
    blocks.append(("narration",
                   "قبل المحادثة، قاعدة مهمة: du لمن هو قريب منك أو في سنك أو أصغر، وSie للرسمي والكبير والغريب. "
                   "وإن لم تكن متأكداً فاستعمل Sie، فالخطأ في هذا الباب يُحسّ. "
                   "لذلك نقول Wie heißt du بين الأصدقاء، وWie heißen Sie في العمل والمصرف والمطار.",
                   "du أم Sie؟", "board", {"bar": "du للمقرّب، Sie للرسمي"}))
    blocks.append(("narration",
                   "والأمر نفسه في الوداع: Auf Wiedersehen في كل مكان رسمي، وTschüss بين الأصدقاء. "
                   "وإن قال لك أحد Wie geht's فالرد الجاهز Danke, gut، وإن لم تكن بخير فقل Nicht so gut.",
                   "الرد على كيف حالك", "board", {"bar": "Danke, gut = شكراً، بخير"}))
    blocks.append(("narration",
                   "لنركبها في محادثة صغيرة. سأسأل وأنت تجيب بصوت عالٍ. "
                   "أنا: Guten Tag. أنت: Guten Tag. أنا: Wie heißt du? أنت: Ich heiße … "
                   "أنا: Woher kommst du? أنت: Ich komme aus Ägypten. أنا: Auf Wiedersehen.",
                   "محادثة كاملة", "board", {"bar": "محادثة كاملة"}))
    blocks.append(("target",
                   "Guten Tag. Wie heißt du? Ich heiße Ahmed. Ich komme aus Ägypten. Auf Wiedersehen.",
                   "Guten Tag · Wie heißt du? · Ich heiße … · Ich komme aus … · Auf Wiedersehen",
                   "board", {"extra_pause": 3.0, "bar": "Guten Tag · Wie heißt du? · Ich heiße … · Ich komme aus Ägypten · Auf Wiedersehen"}))
    blocks.append(("narration",
                   "والآن المحادثة الرسمية نفسها، بالصيغة التي تسمعها في العمل والمصرف. لاحظ الفرق: Sie بدل du.",
                   "المحادثة الرسمية", "board", {"bar": "المحادثة الرسمية بـ Sie"}))
    blocks.append(("target",
                   "Guten Tag. Wie heißen Sie? Ich heiße Ahmed. Woher kommen Sie? Ich komme aus Ägypten. Auf Wiedersehen.",
                   "Guten Tag · Wie heißen Sie? · Ich heiße … · Woher kommen Sie? · Auf Wiedersehen",
                   "board", {"extra_pause": 3.0, "bar": "Guten Tag · Wie heißen Sie? · Ich heiße … · Woher kommen Sie? · Auf Wiedersehen"}))
    blocks.append(("narration",
                   "دورك الآن. قف أمام المرآة وقل: اسمك، ومن أين أنت، ثم ودّع. "
                   "استعمل Ich heiße ثم اسمك، وIch komme aus ثم بلدك. أعدها ثلاث مرات.",
                   "دورك", "board", {"bar": "Ich heiße … · Ich komme aus …"}))
    blocks.append(("target", "Ich heiße Ahmed. Ich komme aus Ägypten.",
                   "Ich heiße … · Ich komme aus …", "board",
                   {"extra_pause": 3.0, "bar": "اسمي … · أنا من …"}))
    blocks.append(("narration",
                   "مراجعة أخيرة: سأقرأ الجمل العشر مرة أخرى بسرعة طبيعية، وأنت تكرر بعد كل جملة.",
                   "مراجعة", "board", {"bar": "مراجعة الجمل"}))
    for de, ar, _n in SENT10[:6]:
        blocks.append(("target", de_sentence(de), "%s — %s" % (de, ar), "board",
                       {"extra_pause": 2.0, "bar": ar}))
    blocks.extend(quiz_reverse([(de, ar, note) for de, ar, note in SENT10]))
    blocks.extend(tail_blocks("%s جمل للتحية والتعريف بالنفس" % COUNT.get(len(SENT10), str(len(SENT10))),
                              "التحية الرسمية Guten Tag تصلح في أي وقت من النهار، وبين الأصدقاء Tschüss",
                              "الجمل العشر"))
    return blocks, title


VOWEL_KEYS = set("AEIOUÄÖÜ")


def alphabet_groups():
    """Five letters per video, so the classification and the practice fit in 5-7 minutes."""
    keys = list(LETTERS.keys())
    return [keys[i:i + 5] for i in range(0, len(keys), 5)]


def build_alphabet(spec_num, title, items):
    """Per letter: German name, Vokal or Konsonant, the sound through three words, then both joined.

    The Arabic narrator (Fusha) never pronounces a German name or word; it introduces,
    the German voice speaks, and the strip translates as each step is spoken.
    """
    blocks = [("title", "في هذا الدرس نأخذ خمسة أصوات: اسم كل حرف بالألماني، ثم نوعه: صوت متحرك أم ساكن، ثم صوته في ثلاث كلمات، ثم الاسم والصوت معاً. استمع وكرر بصوت عالٍ.",
               title, "title", {"sub": "الدرس %d · A1.1" % spec_num, "bar": ""})]
    for k in items:
        it = LETTERS[k]
        low = k.lower()
        latin = LATIN_NAMES.get(k, k)
        ph = PHONEMES.get(k, "")
        is_v = k in VOWEL_KEYS
        # Latin only: a mixed Arabic/Latin line with slashes gets reordered by the
        # bidi algorithm and reads as gibberish
        head = {"big": "%s %s" % (k, low),
                "heading": "%s · %s · %s" % (latin, ph, "Vokal" if is_v else "Konsonant")}
        # 1. the letter and its German name
        blocks.append(("narration", "هذا الحرف. اسمه بالألماني:", "%s %s" % (k, low), "letter",
                       dict(head, onscreen="", bar="")))
        blocks.append(("target", "%s. %s." % (latin, latin), "%s %s" % (k, low), "letter",
                       dict(head, onscreen="", bar=latin, rate="-12%")))
        # 2. Vokal or Konsonant, the German term itself spoken and shown
        term = "Vokal" if is_v else "Konsonant"
        blocks.append(("narration", "هذا الحرف %s. بالألماني:" % ("صوت متحرك" if is_v else "صوت ساكن"),
                       "%s %s" % (k, low), "letter", dict(head, onscreen="", bar="")))
        blocks.append(("target", "%s. %s." % (term, term), "", "letter",
                       dict(head, onscreen="",
                            ar_line="صوت متحرك" if is_v else "صوت ساكن",
                            bar=term, rate="-12%")))
        # 3. the sound through three words
        blocks.append(("narration", "صوته في هذه الكلمات:", "%s %s" % (k, low), "letter",
                       dict(head, onscreen="", bar="")))
        for w in [it["word"]] + list(it["more"]):
            tr = MORE_TR.get(w.lower(), "")
            full = de_shown(w)
            blocks.append(("narration", de_narration(w), full, "board",
                           {"bar": "", "ar_line": tr}))
            blocks.append(("target", "%s. %s." % (full, full), full, "board",
                           {"bar": tr, "ar_line": tr, "rate": "-12%", "extra_pause": 0.8}))
            blocks.append(("narration", "%s." % tr if tr else "اسمع فقط.", full, "board",
                           {"bar": tr, "ar_line": tr}))
        # 4. name and sound joined
        blocks.append(("narration", "الاسم والصوت معاً:", "%s %s" % (k, low), "letter",
                       dict(head, onscreen="", bar="")))
        blocks.append(("target", "%s. %s." % (latin, de_shown(it["word"])),
                       "%s · %s" % (latin, de_shown(it["word"])), "letter",
                       dict(head, onscreen="%s · %s" % (latin, it["word"]),
                            ar_line=it["tr"], bar=it["tr"], rate="-12%")))
    # practice pass over the whole video
    blocks.append(("narration", "نراجع الآن الحروف الخمسة: الاسم، ثم كلمة واحدة من كل حرف.",
                   "مراجعة", "title", {"sub": "مراجعة", "bar": ""}))
    for k in items:
        it = LETTERS[k]
        latin = LATIN_NAMES.get(k, k)
        blocks.append(("target", "%s. %s." % (latin, de_shown(it["word"])),
                       "%s · %s" % (latin, de_shown(it["word"])), "board",
                       {"bar": it["tr"], "ar_line": it["tr"], "rate": "-12%", "extra_pause": 0.8}))
    blocks.append(("narration", "انتهى هذا الجزء. في الجزء القادم نكمل الحروف التالية.",
                   "الدرس القادم", "title", {"sub": "إلى اللقاء", "bar": ""}))
    return blocks, title


def build(spec_num, title, items):
    if spec_num <= len(alphabet_groups()):
        return build_alphabet(spec_num, title, items)
    if items:
        blocks, t = build_letters(spec_num, title, items)
        passes = {2: 6, 3: 2}.get(len(items), 0)
        for k in range(passes):
            blocks.append(("narration", "نعيد الآن كلمات هذا الدرس مرة أخرى، ببطء، ثم نهجئها.",
                           "مراجعة", "board", {"bar": ""}))
            for key in items:
                it = LETTERS.get(key) or SOUNDS.get(key)
                if not it:
                    continue
                w, tr = it["word"], it["tr"]
                blocks.append(("target", "%s … %s." % (w, w), "%s = %s" % (w, tr), "board",
                               {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
                blocks.append(("target", "%s: %s. %s. %s." % (w, spell_latin(w), w, w),
                               "%s — %s" % (w, spell_latin(w)), "board",
                               {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
        return blocks, t
    if spec_num == 11:
        return build_words(spec_num, title, items)
    if spec_num == 12:
        return build_reading(spec_num, title, items)
    return build_sentences(spec_num, title, items)


def build_reading(spec_num, title, items):
    """Review reading: only words whose sounds were introduced in lessons 1-11."""
    seen, words = set(), []
    for table in (LETTERS, SOUNDS):
        for key, it in table.items():
            w = it["word"]
            if w.lower() in seen:
                continue
            seen.add(w.lower())
            words.append((w, it["tr"]))
    words = words[:26]
    blocks = [("title", "في هذا الدرس نقرأ كلمات تعلمناها في الدروس السابقة فقط. لا صوت جديد ولا كلمة جديدة.",
               title, "title", {"sub": "الدرس %d · A1.1" % spec_num})]
    for w, tr in words:
        blocks.append(("narration", "كلمة %s. استمع ثم كرر." % tr, "استمع وكرر", "board", {"bar": tr}))
        blocks.append(("target", "%s … %s." % (w, w), "%s = %s" % (w, tr), "board",
                       {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
        blocks.append(("target", "%s: %s. %s. %s." % (w, spell_latin(w), w, w),
                       "%s — %s" % (w, spell_latin(w)), "board",
                       {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
    blocks.append(("narration", "الآن نقرأ الكلمات مرة أخرى، واحدة واحدة، ببطء. استمع وكرر بعد كل كلمة.",
                   "مراجعة", "board", {"bar": ""}))
    for w, tr in words:
        blocks.append(("target", "%s … %s." % (w, w), "%s = %s" % (w, tr), "board",
                       {"extra_pause": 1.5, "bar": tr, "rate": "-12%"}))
    blocks.append(("target", " · ".join(w for w, _ in words) + ".",
                   " · ".join(w for w, _ in words), "wordlist", {"extra_pause": 3.0, "bar": ""}))
    blocks.append(("narration",
                   "هذه نهاية المرحلة الأولى: الحروف والأصوات. في الدرس القادم نبدأ بالكلمات الأولى: التحية والتعريف بالنفس.",
                   "الدرس القادم", "title", {"sub": "إلى اللقاء", "bar": ""}))
    return blocks, title


def narration_lang():
    """Per-level setting: A1.1 explains in Arabic, A1.2 upward in German only."""
    lv = (LANG.get("levels") or {}).get(LANG.get("level") or "A1.1") or {}
    return lv.get("narration_lang", "ar")


def check_narration_lang(blocks):
    """Refuse to write a lesson whose narration language is not the level's language.

    The German-narration text for A1.2 upward is not authored yet, so this guard
    fails loudly instead of silently shipping Arabic into a German-only level.
    """
    want = narration_lang()
    if want == "ar":
        return
    arabic = sum(1 for b in blocks if b[0] == "narration" and any("\u0600" <= ch <= "\u06ff" for ch in str(b[1])))
    if arabic:
        raise SystemExit("level %s must narrate in %s, but %d narration blocks are still Arabic; "
                         "write the %s narration text first" % (LANG.get("level"), want, arabic, want))


def to_lesson(num, title, blocks):
    check_narration_lang(blocks)
    lid = "a11-%03d" % num
    out = {"id": lid, "title": title}
    out.update(LANG)
    out["footer"] = "الدرس %d · A1.1" % num
    lv = (LANG.get("levels") or {}).get(LANG.get("level") or "A1.1") or {}
    win = lv.get("video_seconds") or [300, 420]
    out["duration_window_sec"] = win
    out["duration_target_sec"] = int((win[0] + win[1]) / 2)
    out["blocks"] = []
    for i, b in enumerate(blocks, 1):
        txt = str(b[1]).replace("?.", "?").replace("….", "…").replace("..", ".")
        blk = {"n": i, "speaker": b[0], "text": txt, "onscreen": b[2],
               "card": b[3] if len(b) > 3 else "board"}
        if len(b) > 4 and isinstance(b[4], dict):
            blk.update(b[4])
        if "bar" not in blk:
            # last resort: the Arabic half of the onscreen line, or a card default
            for sep in (" = ", " — "):
                if sep in blk["onscreen"]:
                    blk["bar"] = blk["onscreen"].split(sep)[-1].strip()
                    break
            else:
                blk["bar"] = {"title": "",
                              "wordlist": "كلمات الدرس",
                              "quiz": "أسئلة الدرس",
                              "letters": "الحروف"}.get(blk["card"], "")
        out["blocks"].append(blk)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--from", dest="start", type=int, default=1)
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
