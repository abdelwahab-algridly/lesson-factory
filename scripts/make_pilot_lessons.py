"""Pilot lesson content for German A1.1 — three hand-written lessons.

Run:  python scripts/make_pilot_lessons.py
Writes lessons/de/A1.1/a11-001.json ... a11-003.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LANG = {"lang": "de", "level": "A1.1", "teacher": "teacher_f1",
        "voice": {"narration": "ar-EG-SalmaNeural", "target": "de-DE-KatjaNeural"},
        "duration_target_sec": 600}


def lesson(lid, title, blocks):
    out = {"id": lid, "title": title}
    out.update(LANG)
    out["blocks"] = []
    for i, b in enumerate(blocks, 1):
        kind, text, onscreen = b[0], b[1], b[2]
        blk = {"n": i, "speaker": kind, "text": text, "onscreen": onscreen,
               "card": b[3] if len(b) > 3 else "board"}
        if len(b) > 4 and isinstance(b[4], dict):
            blk.update(b[4])
        out["blocks"].append(blk)
    return out


# --------------------------------------------------------------------------
# Lesson 1 — A B C D E
# --------------------------------------------------------------------------
L1 = [
    ("title", "أهلاً بيك في أول درس في اللغة الألمانية. الدرس ده هو الأساس اللي كل حاجة بعده هتتبني عليه، "
              "ومش محتاج منك أي حاجة غير إنك تسمع وتكرر بصوت عالي. خد راحتك، واربط الدرس بوقت ثابت كل يوم.",
     "الدرس 1: نطق الحروف الألمانية", "title", {"sub": "من A لـ E"}),

    ("narration", "قبل ما نبدأ، خليني أقولك إزاي الدرس ده شغال. هتسمع شرح بالعامية، وبعد كل حرف هتلاقي تدريب "
                  "صغير بالصوت الألماني، بتسمع وتكرر. لو مكررتش بصوت عالي، الدرس مش هيفيدك، لأن النطق مهارة عضلية.",
     "إزاي تاخد الدرس؟"),

    ("narration", "ناس كتير بتبدأ بحفظ كلمات، وبعدين بتتصدم إن الألمان مش فاهمينها. المشكلة مش في الكلمة، "
                  "المشكلة إن الحرف اللي بيتنطق غلط بيغير الكلمة خالص. عشان كده إحنا هنبدأ من الحروف.",
     "ليه النطق قبل الكلمات؟"),

    ("narration", "الألماني من أحسن اللغات في الحكاية دي، لأن الحرف تقريباً دايمًا له صوت واحد ثابت. "
                  "يعني لو عرفت صوت كل حرف، هتقدر تقرا أي كلمة جديدة أول مرة، من غير ما تكون شفتها قبل كده.",
     "في الألماني: الحرف = صوت ثابت"),

    ("narration", "الدرس النهاردة خمس حروف بس: A و B و C و D و E. خمس حروف، وهنطلع منهم كلمات كاملة، "
                  "وهنعرف غلطة شائعة في كل حرف. يلا نبدأ.",
     "النهاردة: A · B · C · D · E"),

    ("letter", "نبدأ بحرف A. اسمه في الألماني إيه، زي ما بنقول في العربي ألف. وصوته آه مفتوحة، "
               "زي أول كلمة آه. أول كلمة معانا: Apfel، يعني تفاحة.",
     "A a — آه", "letter", {"big": "A a", "heading": "صوت الحرف: آه", "onscreen": "Apfel = تفاحة"}),

    ("target", "A. Apfel.", "Apfel", "letter",
     {"big": "A a", "heading": "قول معايا", "onscreen": "A — Apfel", "extra_pause": 1.0}),

    ("target", "A, A, Apfel.", "A — A — Apfel", "letter",
     {"big": "A a", "heading": "تاني معايا", "onscreen": "A — A — Apfel", "extra_pause": 1.5}),

    ("narration", "بس خد بالك، الحرف A ليه شكلين: طويل وقصير. الطويل بيتقال مطول شوية: Name، يعني اسم. "
                  "والقصير بيتقال سريع: Mann، يعني راجل. نفس الحرف، ومدة مختلفة، والكلمة بتتغير خالص.",
     "A طويلة · A قصيرة"),

    ("target", "Name. Mann.", "Name — Mann", "board", {"extra_pause": 1.5}),

    ("target", "Name … Mann … Name.", "Name · Mann · Name", "board", {"extra_pause": 2.0}),

    ("narration", "عشان تنطق الـ A الطويلة صح، افتح بقك زي ما الدكتور بيقول آه، وسيب الصوت يطلع من الصدر، "
                  "ومطوله. والقصيرة زي ما بتقول آه بسرعة لما حد بيفاجئك.",
     "طريقة النطق"),

    ("narration", "أشهر غلطة: الناس بتمط الـ A في كل الكلمات. الألماني بيسمع الكلمة مطولة، ويفهمها كلمة تانية، "
                  "أو ميفهمش حاجة. فالطول والقصر مش تفصيلة، ده فرق في المعنى.",
     "غلطة شائعة في A"),

    ("target", "Name … Mann … Tag … Vater.", "Name · Mann · Tag · Vater", "board", {"extra_pause": 2.0}),

    ("letter", "الحرف التاني B. اسمه بيه. وصوته ب زي العربي، بس أنعم شوية، والشفتين بيتقفلوا أقل. "
               "Buch، يعني كتاب.",
     "B b — بيه", "letter", {"big": "B b", "heading": "صوت الحرف: ب", "onscreen": "Buch = كتاب"}),

    ("target", "B. Buch.", "Buch", "letter",
     {"big": "B b", "heading": "قول معايا", "onscreen": "B — Buch", "extra_pause": 1.0}),

    ("target", "Buch … bitte … Ball.", "Buch · bitte · Ball", "board", {"extra_pause": 1.5}),

    ("narration", "وهنا قاعدة مهمة جداً: لو الحرف B جه في آخر الكلمة، بيتحول لصوت P. الكلمة halb معناها نص، "
                  "وبتتنطق halp. مش halb. halp.",
     "B في آخر الكلمة = پ"),

    ("target", "halb. halp.", "halb → halp", "board", {"extra_pause": 2.0}),

    ("narration", "وعشان تسمع الفرق، عندك كلمتين متشابهين: Bein، يعني رجل، بالب. وPein، يعني ألم، بالپ. "
                  "الفرق حرف واحد، والنطق هو اللي بيحفظ المعنى.",
     "Bein و Pein"),

    ("target", "Bein … Pein … Bein.", "Bein · Pein · Bein", "board", {"extra_pause": 2.0}),

    ("letter", "الحرف التالت C. اسمه تسيه. ولاحظ حاجة: C لوحدها في الألماني نادرة جداً، "
               "أغلب الوقت بتكون داخلة في تركيبة. لو جه بعدها A أو O أو U، بتتنطق كاف. Computer، كومبيوتر.",
     "C c — تسيه", "letter", {"big": "C c", "heading": "غالباً في تركيبة", "onscreen": "Computer"}),

    ("target", "Computer.", "Computer", "letter",
     {"big": "C c", "heading": "قول معايا", "onscreen": "Computer", "extra_pause": 1.0}),

    ("narration", "ولو جه بعد الـ C حرف E أو I، بتتنطق تس. زي Celsius، سيلسيوس. وcirca، يعني حوالي. "
                  "فالـ C مش صوت واحد، صوتها بيتحدد بالحرف اللي بعدها.",
     "C + E أو I = تس"),

    ("target", "Celsius … circa.", "Celsius · circa", "board", {"extra_pause": 1.5}),

    ("narration", "وفيه تركيبة كمان: CK بتتنطق كاف عادية. زي Zucker، يعني سكر. متقلقش من التركيبات، "
                  "إحنا هناخدها واحدة واحدة في درس مخصوص.",
     "CK = كاف"),

    ("target", "Zucker.", "Zucker", "board", {"extra_pause": 1.0}),

    ("letter", "الحرف الرابع D. اسمه ديه، وصوته د. Danke، يعني شكراً، ودي من أشهر كلمة هتستخدمها في ألمانيا.",
     "D d — ديه", "letter", {"big": "D d", "heading": "صوت الحرف: د", "onscreen": "Danke = شكراً"}),

    ("target", "D. Danke.", "Danke", "letter",
     {"big": "D d", "heading": "قول معايا", "onscreen": "D — Danke", "extra_pause": 1.0}),

    ("target", "Danke schön.", "Danke schön", "board", {"extra_pause": 1.5}),

    ("narration", "ونفس حكاية الـ B بتحصل مع الـ D: لو جه في آخر الكلمة، بيتحول لصوت T. "
                  "Kind، يعني طفل، بتتنطق Kint. وRad، يعني عجلة، بتتنطق Rat.",
     "D في آخر الكلمة = ت"),

    ("target", "Kind. Kint. Rad. Rat.", "Kind → Kint · Rad → Rat", "board", {"extra_pause": 2.0}),

    ("letter", "الحرف الخامس والأخير في الدرس: E. اسمه إيه، وصوته إيه مفتوحة، زي أول كلمة إيه. "
               "Elefant، يعني فيل.",
     "E e — إيه", "letter", {"big": "E e", "heading": "صوت الحرف: إيه", "onscreen": "Elefant = فيل"}),

    ("target", "E. Elefant.", "Elefant", "letter",
     {"big": "E e", "heading": "قول معايا", "onscreen": "E — Elefant", "extra_pause": 1.0}),

    ("narration", "والـ E زي الـ A، ليه تلات حالات. طويلة: Beet، يعني حوض زرع. قصيرة: Bett، يعني سرير. "
                  "وسريعة خفيفة في آخر الكلمة: bitte، يعني لو سمحت.",
     "E طويلة · قصيرة · خفيفة"),

    ("target", "Beet. Bett. bitte.", "Beet · Bett · bitte", "board", {"extra_pause": 2.5}),

    ("narration", "الحالة التالتة دي اسمها schwa، وهي أهم واحدة في الكلام اليومي، لأن نص كلمات الألماني "
                  "بتنتهي بيها: bitte و danke و Katze. لو مطّلتها، الكلام هيبقى غريب. خليها خفيفة وسريعة.",
     "الـ schwa: أهم صوت"),

    ("target", "bitte … danke … Katze.", "bitte · danke · Katze", "board", {"extra_pause": 2.0}),

    ("wordlist", "دلوقتي هنقرا ست كلمات، كلها من الحروف الخمسة اللي خدناها. هقرا الكلمة، وأسيبك تكرر ورايا.",
     "ست كلمات من الدرس", "wordlist",
     {"rows": [{"word": "Apfel", "tr": "تفاحة"}, {"word": "Buch", "tr": "كتاب"},
               {"word": "Computer", "tr": "كمبيوتر"}, {"word": "Danke", "tr": "شكراً"},
               {"word": "Elefant", "tr": "فيل"}, {"word": "bitte", "tr": "لو سمحت"}]}),

    ("target", "Apfel. Buch. Computer.", "Apfel · Buch · Computer", "wordlist",
     {"rows": [{"word": "Apfel", "tr": "تفاحة"}, {"word": "Buch", "tr": "كتاب"},
               {"word": "Computer", "tr": "كمبيوتر"}], "extra_pause": 2.0}),

    ("target", "Danke. Elefant. bitte.", "Danke · Elefant · bitte", "wordlist",
     {"rows": [{"word": "Danke", "tr": "شكراً"}, {"word": "Elefant", "tr": "فيل"},
               {"word": "bitte", "tr": "لو سمحت"}], "extra_pause": 2.0}),

    ("narration", "تعالى نعمل تدريب سمع. هقول كلمتين قريبين من بعض، والفرق بينهم في طول الحرف بس. "
                  "اسمعهما، وحاول تحس بالفرق قبل ما أقولك المعنى.",
     "تدريب سمع: Staat و Stadt"),

    ("target", "Staat … Stadt.", "Staat · Stadt", "board", {"extra_pause": 2.5}),

    ("narration", "Staat بالـ A الطويلة معناها دولة. وStadt بالـ A القصيرة معناها مدينة. "
                  "نفس الحروف تقريباً، والفرق في المدة. لو سمعت الفرق ده، ودنك بدأت تتعود على الألماني.",
     "دولة · مدينة"),

    ("narration", "خلينا نجمع الأخطاء الشائعة في الدرس ده: مط الـ A في كل الكلمات، نطق الـ B في آخر الكلمة ب، "
                  "ونطق الـ E الطويلة في آخر الكلمة. تلات أخطاء، لو عرفتهم، سبقت نص المبتدئين.",
     "الأخطاء الشائعة"),

    ("quiz", "سؤال المراجعة الأول: كلمة Bett، بالـ E القصيرة، معناها إيه؟", "Bett = ؟", "quiz",
     {"options": ["سرير", "حوض زرع", "كتاب"]}),

    ("narration", "الإجابة الصح: سرير. ولو طولنا الـ E، بقت Beet، يعني حوض زرع. حرف واحد، وكلمة مختلفة تماماً.",
     "الإجابة: سرير"),

    ("quiz", "سؤال تاني: كلمة halb بتتنطق إزاي؟", "halb = ؟", "quiz",
     {"options": ["halb بالب", "halp بالپ", "hab"]}),

    ("narration", "الإجابة الصح: halp بالپ، لأن الـ B في آخر الكلمة بتتحول لـ P. نفس القاعدة مع الـ D.",
     "الإجابة: halp"),

    ("quiz", "آخر سؤال: كلمة Celsius، الـ C بتتنطق إيه؟", "Celsius", "quiz",
     {"options": ["كاف", "تس", "ش"]}),

    ("narration", "الإجابة الصح: تس، لأن بعد الـ C جه حرف E. ولو كان بعدها A، كانت هتبقى كاف.",
     "الإجابة: تس"),

    ("narration", "نلخص في تلات نقط. أولاً: الألماني بيتكتب زي ما بيتنطق تقريباً، والحرف له صوت ثابت. "
                  "ثانياً: الحروف المتحركة A و E ليها مدة، طويلة أو قصيرة، والمدة بتغير المعنى. "
                  "ثالثاً: B في آخر الكلمة بتبقى پ، وD في آخر الكلمة بتبقى ت.",
     "التلخيص في 3 نقط"),

    ("narration", "واجبك قبل الدرس الجاي: اكتب الخمس كلمات دول في ورقة: Apfel و Buch و Danke و Elefant و bitte، "
                  "وقراهم بصوت عالي عشر مرات كل يوم. ومتستعجلش، النطق عضلة، وبتتقوى بالتكرار مش بالحفظ.",
     "واجبك"),

    ("narration", "في الدرس الجاي هنكمل الحروف من F لـ K، وهنكتشف حروف بتتنطق عكس اللي مكتوب، زي J و V. "
                  "لو الدرس ده فادك، كمّل، لأن كل حرف هتتعلمه هيفتح لك كلمات جديدة. أشوفك في الدرس الجاي.",
     "الدرس الجاي: F → K", "title", {"sub": "إلى اللقاء"}),
]


# --------------------------------------------------------------------------
# Lesson 2 — F G H I J K
# --------------------------------------------------------------------------
L2 = [
    ("title", "أهلاً بيك في الدرس التاني. النهاردة هنكمل الحروف من F لـ K، وهنقابل حروف بتتنطق عكس اللي مكتوب، "
              "وهنبدأ نقرا كلمات من تلات حروف. قبل ما نبدأ، مراجعة سريعة على درس فات.",
     "الدرس 2: الحروف من F لـ K", "title", {"sub": "F · G · H · I · J · K"}),

    ("narration", "مراجعة في عشر ثواني: الألماني الحرف فيه صوت ثابت، والـ A والـ E ليهم مدة طويلة وقصيرة، "
                  "والـ B في آخر الكلمة بتتحول لپ، والـ D في آخر الكلمة بتتحول لت. لو فاكرهم، إحنا جاهزين.",
     "مراجعة سريعة"),

    ("letter", "نبدأ بحرف F. اسمه إف، وصوته ف زي العربي بالظبط. Fisch، يعني سمكة. سهلة، مش كده؟",
     "F f — إف", "letter", {"big": "F f", "heading": "صوت الحرف: ف", "onscreen": "Fisch = سمكة"}),

    ("target", "F. Fisch.", "Fisch", "letter",
     {"big": "F f", "heading": "قول معايا", "onscreen": "F — Fisch", "extra_pause": 1.0}),

    ("narration", "بس خد بالك من حاجة: الحرف V في الألماني بيتنطق ف كمان، مش ڤ. فكلمة Vater، يعني أب، "
                  "بتتنطق Fater. وكلمة vier، يعني أربعة، بتتنطق fier.",
     "V = ف"),

    ("target", "Vater … vier.", "Vater · vier", "board", {"extra_pause": 1.5}),

    ("letter", "الحرف التاني G. اسمه جيه، وصوته ج زي الجيم المصرية في جمل. Garten، يعني جنينة.",
     "G g — جيه", "letter", {"big": "G g", "heading": "صوت الحرف: ج", "onscreen": "Garten = جنينة"}),

    ("target", "G. Garten.", "Garten", "letter",
     {"big": "G g", "heading": "قول معايا", "onscreen": "G — Garten", "extra_pause": 1.0}),

    ("narration", "وعندنا هنا نفس حكاية الـ B والـ D، بس بشكل مختلف: الـ G في آخر الكلمة بتتحول لصوت خفيف "
                  "شبه الخاء. Tag، يعني يوم، بتتنطق Tach. ولو الـ G جت في وسط الكلمة بعد حرف ساكن، بتبقى كاف.",
     "G في آخر الكلمة"),

    ("target", "Tag … Tach.", "Tag → Tach", "board", {"extra_pause": 2.0}),

    ("letter", "الحرف التالت H. اسمه ها، وصوته ه زي العربي. Haus، يعني بيت.",
     "H h — ها", "letter", {"big": "H h", "heading": "صوت الحرف: ه", "onscreen": "Haus = بيت"}),

    ("target", "H. Haus.", "Haus", "letter",
     {"big": "H h", "heading": "قول معايا", "onscreen": "H — Haus", "extra_pause": 1.0}),

    ("narration", "وفيه وظيفة تانية للـ H، وهي مهمة جداً: لو جت بعد حرف متحرك، مش بتتنطق خالص، "
                  "وبتخلي الحرف اللي قبلها طويل. زي Zahl، يعني رقم، بتتنطق Tsal. والـ A بتبقى طويلة.",
     "H صامتة تطول الحرف"),

    ("target", "Zahl … Zahn.", "Zahl · Zahn", "board", {"extra_pause": 1.5}),

    ("letter", "الحرف الرابع I. اسمه إي، وصوته إ قصيرة زي في كلمة ist، يعني هو. "
               "وفي نفس الوقت ممكن تكون طويلة زي في Kino، يعني سينما.",
     "I i — إي", "letter", {"big": "I i", "heading": "إ قصيرة أو طويلة", "onscreen": "ist = هو"}),

    ("target", "ist … Kino.", "ist · Kino", "letter",
     {"big": "I i", "heading": "قول معايا", "onscreen": "ist — Kino", "extra_pause": 2.0}),

    ("narration", "أشهر غلطة مع الـ I: نطقها زي الإنجليزي آي. لأ. الألماني بيقول إ. "
                  "كلمة Fisch مش Faish، دي Fish. خليها إ قصيرة وسريعة.",
     "مش آي، دي إ"),

    ("target", "Fisch … Kino … ist.", "Fisch · Kino · ist", "board", {"extra_pause": 2.0}),

    ("letter", "الحرف الخامس J. اسمه يوت، وصوته ي زي العربي، مش ج. Ja، يعني أيوه. وJahr، يعني سنة.",
     "J j — يوت", "letter", {"big": "J j", "heading": "صوت الحرف: ي", "onscreen": "Ja = أيوه"}),

    ("target", "J. Ja. Jahr.", "Ja · Jahr", "letter",
     {"big": "J j", "heading": "قول معايا", "onscreen": "Ja — Jahr", "extra_pause": 1.5}),

    ("narration", "الـ J من الحروف اللي بتضحك الناس، لأن الإنجليزي اللي بيتكلم ألماني بيقول جيم، "
                  "والألماني مش فاهم. خليها ي من أول يوم: Ja، Jahr، jung يعني صغير.",
     "J = ي مش ج"),

    ("target", "Ja … Jahr … jung.", "Ja · Jahr · jung", "board", {"extra_pause": 1.5}),

    ("letter", "آخر حرف النهاردة: K. اسمه كا، وصوته ك. Katze، يعني قطة.",
     "K k — كا", "letter", {"big": "K k", "heading": "صوت الحرف: ك", "onscreen": "Katze = قطة"}),

    ("target", "K. Katze.", "Katze", "letter",
     {"big": "K k", "heading": "قول معايا", "onscreen": "K — Katze", "extra_pause": 1.0}),

    ("narration", "وفيه حاجة مهمة: الألماني بيعمل فرق واضح بين الكاف اللي بتطلع من الزور "
                  "والكاف العادية. كلمة Kaffee يعني قهوة، وKuchen يعني كيكة. اسند الكاف على سقف الحلق.",
     "الكاف الألمانية"),

    ("target", "Kaffee … Kuchen.", "Kaffee · Kuchen", "board", {"extra_pause": 1.5}),

    ("wordlist", "تعالى نقرا ست كلمات جديدة. كلها من الحروف اللي خدناها النهاردة ومعاها كلمة من الدرس اللي فات.",
     "ست كلمات جديدة", "wordlist",
     {"rows": [{"word": "Fisch", "tr": "سمكة"}, {"word": "Garten", "tr": "جنينة"},
               {"word": "Haus", "tr": "بيت"}, {"word": "Ja", "tr": "أيوه"},
               {"word": "Katze", "tr": "قطة"}, {"word": "Kino", "tr": "سينما"}]}),

    ("target", "Fisch. Garten. Haus.", "Fisch · Garten · Haus", "wordlist",
     {"rows": [{"word": "Fisch", "tr": "سمكة"}, {"word": "Garten", "tr": "جنينة"},
               {"word": "Haus", "tr": "بيت"}], "extra_pause": 2.0}),

    ("target", "Ja. Katze. Kino.", "Ja · Katze · Kino", "wordlist",
     {"rows": [{"word": "Ja", "tr": "أيوه"}, {"word": "Katze", "tr": "قطة"},
               {"word": "Kino", "tr": "سينما"}], "extra_pause": 2.0}),

    ("narration", "دلوقتي أول مرة نقرا كلمات من غير ما نشرح حرف حرف. هقرا الكلمة، وانت حاول تقراها بعدي "
                  "من غير ما تبص على الترجمة. الكلمات: Haus و Fisch و Katze.",
     "اقرا لوحدك"),

    ("target", "Haus … Fisch … Katze.", "Haus · Fisch · Katze", "board", {"extra_pause": 2.5}),

    ("narration", "تمام. لو عرفت تقراها، يبقى انت فعلاً بدأت تقرا ألماني، مش بتحفظ. "
                  "ودي الحاجة اللي بتفرق بين اللي بيتعلم واللي بيحفظ.",
     "انت بدأت تقرا"),

    ("quiz", "سؤال المراجعة الأول: حرف J بيتنطق إيه في كلمة Ja؟", "Ja = ؟", "quiz",
     {"options": ["ج", "ي", "خ"]}),

    ("narration", "الإجابة الصح: ي. Ja يعني أيوه، وبتتنطق Ya.",
     "الإجابة: ي"),

    ("quiz", "سؤال تاني: كلمة Tag بتتنطق إزاي؟", "Tag = ؟", "quiz",
     {"options": ["Tag بالج", "Tach بالخ", "Tak"]}),

    ("narration", "الإجابة الصح: Tach، لأن الـ G في آخر الكلمة بتخف لصوت قريب من الخاء.",
     "الإجابة: Tach"),

    ("quiz", "آخر سؤال: كلمة Vater، الـ V بتتنطق إيه؟", "Vater", "quiz",
     {"options": ["ڤ", "ف", "ب"]}),

    ("narration", "الإجابة الصح: ف. Vater بتتنطق Fater، يعني أب.",
     "الإجابة: ف"),

    ("narration", "تلات نقط قبل ما نقفل. أولاً: V بتتنطق ف، وJ بتتنطق ي، وZ بتتنطق تس. "
                  "ثانياً: الـ H بعد الحرف المتحرك بتطوله ومبتتنطقش. ثالثاً: G في آخر الكلمة بتخف.",
     "التلخيص"),

    ("narration", "واجبك: اقرا الكلمات الست بصوت عالي، وسجل نفسك بالموبايل، واسمع التسجيل وقارن. "
                  "التسجيل هو أسرع طريقة تكتشف غلطك بنفسك من غير مدرس.",
     "واجبك: سجل نفسك"),

    ("narration", "الدرس الجاي هو أهم درس في المستوى كله: الأصوات المركبة. sch و ch و ei و ie و au. "
                  "الحروف دي هي اللي بتخلي الألماني يبان ألماني. متفوتهوش.",
     "الدرس الجاي: الأصوات المركبة", "title", {"sub": "sch · ch · ei · ie · au"}),
]


# --------------------------------------------------------------------------
# Lesson 3 — compound sounds
# --------------------------------------------------------------------------
L3 = [
    ("title", "أهلاً بيك في الدرس التالت، وهو أهم درس في المستوى كله. النهاردة مش حروف، النهاردة أصوات مركبة: "
              "حرفين أو تلاتة بيتجمعوا ويعملوا صوت واحد جديد. دي الحاجة اللي بتخلي نطقك يبان ألماني.",
     "الدرس 3: الأصوات المركبة", "title", {"sub": "sch · ch · ei · ie · au · eu"}),

    ("narration", "ليه الدرس ده مهم للدرجة دي؟ لأن نص كلمات الألماني فيها صوت مركب واحد على الأقل. "
                  "ولو نطقت الحروف منفصلة، الكلمة بتتكسر والألماني مش بيفهمها. خد مثال: Schule.",
     "ليه مهم؟"),

    ("narration", "كلمة Schule يعني مدرسة. مكتوبة S-C-H-U-L-E. لو نطقتها حرف حرف هتبقى سكوله، "
                  "والألماني مش هيعرفها. الصح: شوله. لأن S-C-H مع بعض = ش.",
     "Schule = شوله"),

    ("letter", "نبدأ بـ SCH. تلات حروف، صوت واحد: ش. زي الشين العربي بالظبط. Schule، شوله، يعني مدرسة.",
     "SCH = ش", "letter", {"big": "SCH", "heading": "صوت واحد: ش", "onscreen": "Schule = مدرسة"}),

    ("target", "Schule.", "Schule", "letter",
     {"big": "SCH", "heading": "قول معايا", "onscreen": "Schule", "extra_pause": 1.0}),

    ("target", "Schule … schön … Fisch.", "Schule · schön · Fisch", "board", {"extra_pause": 2.0}),

    ("narration", "خد بالك من حاجة مهمة: SCH = ش، لكن S لوحدها في أول الكلمة قبل حرف متحرك = ز. "
                  "زي Sonne، زونه، يعني شمس. فالـ S مش ش، والـ SCH هي اللي ش.",
     "S = ز · SCH = ش"),

    ("target", "Sonne … Schule.", "Sonne · Schule", "board", {"extra_pause": 2.0}),

    ("letter", "بعدها CH. وده أصعب صوت شوية، لأن ليه شكلين. الشكل الأول: خ، زي البخار. "
               "Buch، بوخ، يعني كتاب. وNacht، ناخت، يعني ليل.",
     "CH = خ", "letter", {"big": "CH", "heading": "خ من الزور", "onscreen": "Buch = كتاب"}),

    ("target", "Buch … Nacht.", "Buch · Nacht", "letter",
     {"big": "CH", "heading": "قول معايا", "onscreen": "Buch · Nacht", "extra_pause": 2.0}),

    ("narration", "والشكل التاني أرق: بيتقال قدام الحروف اللي بتطلع من قدام البق، زي I وE. "
                  "زي ich، إش، يعني أنا. وmilch، ميلش، يعني لبن. الصوت هنا ش خفيفة من قدام.",
     "CH بعد I و E = ش خفيفة"),

    ("target", "ich … milch.", "ich · milch", "board", {"extra_pause": 2.0}),

    ("narration", "القاعدة بسيطة: لو الـ CH بعد A أو O أو U، قولها خ من الزور. لو بعد I أو E، قولها ش خفيفة. "
                  "ومتقلقش لو مش مظبوطة من أول مرة، ده صوت بياخد وقت.",
     "قاعدة الـ CH"),

    ("letter", "بعدها EI. حرفين، وصوت واحد: آي. زي كلمة ein، آين، يعني واحد أو أداة نكرة. "
               "وWein، ڤاين، يعني نبيت.",
     "EI = آي", "letter", {"big": "EI", "heading": "صوت واحد: آي", "onscreen": "ein = واحد"}),

    ("target", "ein … Wein … mein.", "ein · Wein · mein", "letter",
     {"big": "EI", "heading": "قول معايا", "onscreen": "ein · Wein · mein", "extra_pause": 2.0}),

    ("narration", "وهنا غلطة كبيرة بيعملها كل مبتدئ: IE مش آي. الـ IE صوتها إي طويلة. "
                  "Liebe، ليبه، يعني حب. وvier، فير، يعني أربعة. عكس الإنجليزي بالظبط.",
     "IE = إي طويلة"),

    ("target", "Liebe … vier … Bier.", "Liebe · vier · Bier", "board", {"extra_pause": 2.0}),

    ("narration", "يعني EI = آي، وIE = إي. الاتنين نفس الحرفين بمكان مختلف، وصوت مختلف تماماً. "
                  "ده أشهر لخبطة في الألماني، ولو ظبطتها، نطقك هيبقى أوضح من نص المتعلمين.",
     "EI و IE: فرق كبير"),

    ("target", "Wein … Wien.", "Wein · Wien", "board", {"extra_pause": 2.5}),

    ("narration", "شوف المثال ده: Wein يعني نبيت، وWien هي عاصمة النمسا. نفس الحرفين، والفرق في الترتيب، "
                  "والنتيجة بلد ومشروب.",
     "نبيت · ڤيينا"),

    ("letter", "بعدها AU. صوت واحد: آو. زي Haus، هاوس، يعني بيت. وBaum، باوم، يعني شجرة.",
     "AU = آو", "letter", {"big": "AU", "heading": "صوت واحد: آو", "onscreen": "Haus = بيت"}),

    ("target", "Haus … Baum … Frau.", "Haus · Baum · Frau", "letter",
     {"big": "AU", "heading": "قول معايا", "onscreen": "Haus · Baum · Frau", "extra_pause": 2.0}),

    ("letter", "وآخر صوت معانا النهاردة: EU، وأخته ÄU. صوتهم أوي. زي neu، نوي، يعني جديد. "
               "وHäuser، هويزر، يعني بيوت.",
     "EU = أوي", "letter", {"big": "EU", "heading": "صوت واحد: أوي", "onscreen": "neu = جديد"}),

    ("target", "neu … neun … Häuser.", "neu · neun · Häuser", "letter",
     {"big": "EU", "heading": "قول معايا", "onscreen": "neu · neun · Häuser", "extra_pause": 2.0}),

    ("narration", "وفيه تركيبتين بيغفلوا عنهم كتير: ST وSP في أول الكلمة بيتنطقوا شت وشب. "
                  "Stadt، شتات، يعني مدينة. وSport، شبورت، يعني رياضة.",
     "ST = شت · SP = شب"),

    ("target", "Stadt … Sport … Straße.", "Stadt · Sport · Straße", "board", {"extra_pause": 2.0}),

    ("narration", "بس خد بالك: القاعدة دي في أول الكلمة بس. لو ST في وسط الكلمة أو آخرها، بترجع ست عادية. "
                  "زي Fenster، فينستر، يعني شباك. وist، إست، يعني هو.",
     "ST في الوسط = ست"),

    ("target", "Fenster … ist.", "Fenster · ist", "board", {"extra_pause": 1.5}),

    ("wordlist", "تعالى نقرا كلمات النهاردة كلها. كل كلمة فيها صوت مركب من اللي خدناه.",
     "كلمات الأصوات المركبة", "wordlist",
     {"rows": [{"word": "Schule", "tr": "مدرسة"}, {"word": "Buch", "tr": "كتاب"},
               {"word": "Wein", "tr": "نبيت"}, {"word": "Liebe", "tr": "حب"},
               {"word": "Haus", "tr": "بيت"}, {"word": "neu", "tr": "جديد"}]}),

    ("target", "Schule. Buch. Wein.", "Schule · Buch · Wein", "wordlist",
     {"rows": [{"word": "Schule", "tr": "مدرسة"}, {"word": "Buch", "tr": "كتاب"},
               {"word": "Wein", "tr": "نبيت"}], "extra_pause": 2.0}),

    ("target", "Liebe. Haus. neu.", "Liebe · Haus · neu", "wordlist",
     {"rows": [{"word": "Liebe", "tr": "حب"}, {"word": "Haus", "tr": "بيت"},
               {"word": "neu", "tr": "جديد"}], "extra_pause": 2.0}),

    ("narration", "دلوقتي جملة كاملة. Ich liebe meine Schule. يعني أنا بحب مدرستي. "
                  "لاحظ كام صوت مركب في الجملة الصغيرة دي: خ في ich، إي في liebe، آي في meine، ش في Schule.",
     "جملة كاملة"),

    ("target", "Ich liebe meine Schule.", "Ich liebe meine Schule", "board", {"extra_pause": 2.5}),

    ("quiz", "سؤال المراجعة الأول: كلمة Schule، الـ SCH بتتنطق إيه؟", "Schule = ؟", "quiz",
     {"options": ["سك", "ش", "ز"]}),

    ("narration", "الإجابة الصح: ش. Schule يعني مدرسة، وبتتنطق شوله.",
     "الإجابة: ش"),

    ("quiz", "سؤال تاني: كلمة Wein فيها EI، وصوتها إيه؟", "Wein = ؟", "quiz",
     {"options": ["إي", "آي", "آو"]}),

    ("narration", "الإجابة الصح: آي. Wein يعني نبيت. ولو كانت Wien، كانت ڤيينا، العاصمة.",
     "الإجابة: آي"),

    ("quiz", "آخر سؤال: كلمة Stadt في أولها ST، بتتنطق إزاي؟", "Stadt = ؟", "quiz",
     {"options": ["ستات", "شتات", "شبورت"]}),

    ("narration", "الإجابة الصح: شتات، لأن ST في أول الكلمة بتتنطق شت.",
     "الإجابة: شتات"),

    ("narration", "تلات نقط للتلخيص. أولاً: SCH ش، وCH خ أو ش خفيفة حسب الحرف اللي قبلها. "
                  "ثانياً: EI آي وIE إي طويلة، وده أهم فرق في الدرس. ثالثاً: ST وSP في أول الكلمة شت وشب.",
     "التلخيص"),

    ("narration", "واجبك: خد ورقة واكتب عشر كلمات فيها صوت مركب من اللي خدناه، واقراهم بصوت عالي. "
                  "ولو غلطت في كلمة، متكملش، ارجع للكلمة لوحدها لحد ما تظبط.",
     "واجبك"),

    ("narration", "كده خلصنا الحروف والأصوات الأساسية في الألماني. من الدرس الجاي هبدأ نستخدم الحروف دي "
                  "في كلمات وجمل كاملة، وهنبدأ نتكلم ألماني من أول يوم. مبروك عليك، انت خلصت أهم جزء.",
     "الدرس الجاي: أول جملة ألماني", "title", {"sub": "مبروك"}),
]


def main():
    outdir = os.path.join(ROOT, "lessons", "de", "A1.1")
    os.makedirs(outdir, exist_ok=True)
    data = [
        (1, "نطق الحروف الألمانية: A · B · C · D · E", L1),
        (2, "الحروف الألمانية: F · G · H · I · J · K", L2),
        (3, "الأصوات المركبة: sch · ch · ei · ie · au · eu", L3),
    ]
    for num, title, blocks in data:
        lid = "a11-%03d" % num
        obj = lesson(lid, title, blocks)
        path = os.path.join(outdir, lid + ".json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(obj, fh, ensure_ascii=False, indent=1)
        chars = sum(len(b[1]) for b in blocks)
        print("wrote", path, len(blocks), "blocks", chars, "chars")


if __name__ == "__main__":
    main()
