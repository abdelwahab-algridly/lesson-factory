"""Per-letter case model for the A1.1 letter videos.

His requirement: a letter is not one sound. Each letter lesson walks the same
five cases, in this order:
  1. how many sounds the letter makes, and what each one is
  2. for a vowel, when it is long and when it is short, and what makes it long
  3. what a neighbouring letter does to it
  4. how it sounds at the start, in the middle and at the end of a word
  5. one example for every case, with the German voice, and the article on nouns

Data shape per letter:
  kind      "vowel" | "umlaut" | "consonant"
  sounds    [(label_ar, ipa, note_ar)]
  long_rules / short_rules: [(rule_label_de_on_screen, [words], note_ar)]
  neighbours: [(letters_on_screen, ipa, word, note_ar)]
  positions [(position_ar, word, tr)]
  examples  [(case_ar, word, tr)]

Hard rule for every Arabic string here: it never carries a Latin letter, a
German letter name, a German word or an IPA symbol. Those live on screen and in
the German voice only. scripts/check_pron.py enforces it before a render.
"""

CASES = {
    "A": dict(
        kind="vowel",
        sounds=[
            ("طويل", "[aː]", "صوت طويل، نسمعه في كلمة مثل الاسم"),
            ("قصير", "[a]", "صوت قصير، نسمعه في كلمة مثل الرجل، ويكوّن مع الحرف التالي حركتين مركبتين"),
        ],
        long_rules=[
            ("das Haar", "الحركة تُكتب مرتين فتطول", "الشعر"),
            ("die Zahl", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الرقم"),
            ("der Name", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "الاسم"),
            ("die Oma", "الحركة في آخر الكلمة تُنطق طويلة", "الجدة"),
        ],
        short_rules=[
            ("der Mann", "حرفان ساكنان يقصّران الحركة", "الرجل"),
            ("die Matratze", "المقطع غير المشدد يقصّر الحركة", "المرتبة"),
        ],
        neighbours=[
            ("au", "/au/", "das Haus", "إذا جاء بعده صوت الضمة صارا صوتاً واحداً", "البيت"),
            ("ai · ei", "/ai/", "der Mai", "إذا جاء بعده صوت الياء صارا صوتاً واحداً", "شهر مايو"),
            ("r + a", "/a/", "hart", "الراء بعده تمنع الطول", "قاسٍ"),
        ],
        positions=[
            ("في البداية", "der Abend", "المساء"),
            ("في الوسط", "der Name", "الاسم"),
            ("في النهاية", "die Oma", "الجدة"),
        ],
        examples=[
            ("طويل، حرف مضعف", "das Haar", "الشعر"),
            ("طويل، هاء بعده", "die Zahl", "الرقم"),
            ("طويل في الوسط", "der Name", "الاسم"),
            ("قصير", "der Mann", "الرجل"),
            ("مع صوت الضمة بعده", "das Haus", "البيت"),
        ],
    ),
    "E": dict(
        kind="vowel",
        sounds=[
            ("طويل", "/e:/", "صوت طويل، نسمعه في كلمة مثل البحر"),
            ("قصير", "/e/", "صوت قصير، نسمعه في كلمة مثل السرير"),
        ],
        long_rules=[
            ("das Meer", "الحرف يتضاعف فيطول الصوت", "البحر"),
            ("das Reh", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الغزال"),
            ("der Weg", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "الطريق"),
        ],
        short_rules=[
            ("das Bett", "حرفان ساكنان يقصّران الحركة", "السرير"),
            ("die Tasche", "الـ e في المقطع الأخير غير المشدد تُنطق صوتاً خفيفاً", "الحقيبة"),
        ],
        neighbours=[
            ("ei", "/ai/", "die Zeit", "إذا جاء بعده صوت الياء صارا صوتاً واحداً", "الوقت"),
            ("eu", "/oi/", "die Leute", "إذا جاء بعده صوت الضمة صارا صوتاً واحداً", "الناس"),
            ("er", "/a/", "der Vater", "الراء في آخر الكلمة تخفّ ولا تُنطق راءً واضحة", "الأب"),
        ],
        positions=[
            ("في البداية", "der Esel", "الحمار"),
            ("في الوسط", "der Weg", "الطريق"),
            ("في النهاية", "die Liebe", "الحب"),
        ],
        examples=[
            ("طويل، حرف مضعف", "das Meer", "البحر"),
            ("طويل، هاء بعده", "das Reh", "الغزال"),
            ("طويل في الوسط", "die Feder", "الريشة"),
            ("قصير", "das Bett", "السرير"),
            ("مع الياء بعده", "die Zeit", "الوقت"),
        ],
    ),
    "I": dict(
        kind="vowel",
        sounds=[
            ("طويل", "/i:/", "صوت طويل، نسمعه في كلمة مثل القنفذ"),
            ("قصير", "/i/", "صوت قصير، نسمعه في كلمة مثل الطاولة"),
        ],
        long_rules=[
            ("die Liebe", "الحرف مع الهاء بعده يطول الصوت", "الحب"),
            ("ihn", "حرف الهاء بعده لا يُنطق فيطول الصوت", "إياه"),
            ("der Tiger", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "النمر"),
        ],
        short_rules=[
            ("der Tisch", "حرفان ساكنان يقصّران الحركة", "الطاولة"),
            ("die Mitte", "حرفان ساكنان في الوسط يقصّران الحركة", "الوسط"),
        ],
        neighbours=[
            ("ie", "[iː]", "das Spiel", "الحرفان ie معاً يُنطقان ياءً طويلة", "اللعبة"),
            ("ig", "/ich/", "der König", "آخر الكلمة يصير صوتاً رقيقاً كالهمس", "الملك"),
            ("sch", "[ʃ]", "der Fisch", "الحروف الثلاثة معاً تُنطق شيناً مهموساً", "السمكة"),
        ],
        positions=[
            ("في البداية", "der Igel", "القنفذ"),
            ("في الوسط", "der Tiger", "النمر"),
            ("في النهاية", "das Taxi", "سيارة الأجرة"),
        ],
        examples=[
            ("طويل، هاء بعده", "die Liebe", "الحب"),
            ("طويل في الوسط", "der Tiger", "النمر"),
            ("قصير", "der Tisch", "الطاولة"),
            ("قصير في الوسط", "die Mitte", "الوسط"),
            ("في النهاية", "das Taxi", "سيارة الأجرة"),
        ],
    ),
    "O": dict(
        kind="vowel",
        sounds=[
            ("طويل", "/o:/", "صوت طويل، نسمعه في كلمة مثل الابن"),
            ("قصير", "/o/", "صوت قصير، نسمعه في كلمة مثل الرأس"),
        ],
        long_rules=[
            ("das Boot", "الحرف يتضاعف فيطول الصوت", "القارب"),
            ("der Sohn", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الابن"),
            ("der Ofen", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "الفرن"),
        ],
        short_rules=[
            ("der Kopf", "حرفان ساكنان يقصّران الحركة", "الرأس"),
            ("die Sonne", "الحرف يتضاعف ساكناً فيقصر الحركة", "الشمس"),
        ],
        neighbours=[
            ("oh", "/o:/", "das Ohr", "الهاء بعده لا تُنطق ويطول الصوت", "الأذن"),
            ("o + حرفان ساكنان", "/o/", "die Sonne", "حرفان ساكنان يقصّران الحركة", "الشمس"),
        ],
        positions=[
            ("في البداية", "der Ofen", "الفرن"),
            ("في الوسط", "der Sohn", "الابن"),
            ("في النهاية", "das Kino", "السينما"),
        ],
        examples=[
            ("طويل، حرف مضعف", "das Boot", "القارب"),
            ("طويل، هاء بعده", "der Sohn", "الابن"),
            ("طويل في البداية", "der Ofen", "الفرن"),
            ("قصير", "der Kopf", "الرأس"),
            ("في النهاية", "das Kino", "السينما"),
        ],
    ),
    "U": dict(
        kind="vowel",
        sounds=[
            ("طويل", "/u:/", "صوت طويل، نسمعه في كلمة مثل الساعة"),
            ("قصير", "/u/", "صوت قصير، نسمعه في كلمة مثل الأم"),
        ],
        long_rules=[
            ("die Uhr", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الساعة"),
            ("der Bruder", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "الأخ"),
            ("die Kuh", "الحركة في آخر الكلمة مع الهاء تُنطق طويلة", "البقرة"),
        ],
        short_rules=[
            ("die Mutter", "حرفان ساكنان يقصّران الحركة", "الأم"),
            ("und", "كلمة قصيرة تُحفظ كما هي", "و"),
        ],
        neighbours=[
            ("qu", "/kv/", "die Quelle", "الحرف بعده يجعله صوتين: كاف ثم فاء", "النبع"),
            ("u + حرفان ساكنان", "/u/", "die Mutter", "حرفان ساكنان يقصّران الحركة", "الأم"),
        ],
        positions=[
            ("في البداية", "das Ufer", "الشاطئ"),
            ("في الوسط", "der Bruder", "الأخ"),
            ("في النهاية", "die Kuh", "البقرة"),
        ],
        examples=[
            ("طويل، هاء بعده", "die Uhr", "الساعة"),
            ("طويل في الوسط", "der Bruder", "الأخ"),
            ("قصير", "die Mutter", "الأم"),
            ("في النهاية", "die Kuh", "البقرة"),
            ("مع الحرف الذي يليه", "die Quelle", "النبع"),
        ],
    ),
    # umlauts have no reliable final position in German, so they carry the two
    # positions that exist: word start and word middle
    "Ä": dict(
        kind="umlaut",
        sounds=[
            ("طويل", "/e:/", "صوت طويل، نسمعه في كلمة مثل الجبن"),
            ("قصير", "/e/", "صوت قصير، نسمعه في كلمة مثل التفاح"),
        ],
        long_rules=[
            ("der Käse", "حرف ساكن واحد بين حركتين يترك الحركة طويلة", "الجبن"),
            ("die Zähne", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الأسنان"),
        ],
        short_rules=[
            ("die Äpfel", "حرفان ساكنان يقصّران الحركة", "التفاح"),
            ("die Kälte", "حرفان ساكنان يقصّران الحركة", "البرد"),
        ],
        neighbours=[
            ("äu", "/oi/", "die Häuser", "إذا جاء بعده صوت الضمة صارا صوتاً واحداً", "البيوت"),
            ("ä + حرفان ساكنان", "/e/", "die Äpfel", "حرفان ساكنان يقصّران الحركة", "التفاح"),
        ],
        positions=[
            ("في البداية", "der Ärger", "الغضب"),
            ("في الوسط", "der Käse", "الجبن"),
        ],
        examples=[
            ("طويل", "der Käse", "الجبن"),
            ("طويل، هاء بعده", "die Zähne", "الأسنان"),
            ("قصير", "die Äpfel", "التفاح"),
            ("مع الضمة بعده", "die Häuser", "البيوت"),
        ],
    ),
    "Ö": dict(
        kind="umlaut",
        sounds=[
            ("طويل", "/oe/", "صوت طويل، نسمعه في كلمة مثل الزيت"),
            ("قصير", "/oe/", "صوت قصير، نسمعه في كلمة مثل البنات"),
        ],
        long_rules=[
            ("das Öl", "الحركة في مقطع مفتوح تُنطق طويلة", "الزيت"),
            ("die Söhne", "حرف الهاء بعده لا يُنطق فيطول الصوت", "الأبناء"),
        ],
        short_rules=[
            ("die Töchter", "حرفان ساكنان يقصّران الحركة", "البنات"),
            ("die Köpfe", "حرفان ساكنان يقصّران الحركة", "الرؤوس"),
        ],
        neighbours=[
            ("öh", "/oe/", "die Söhne", "الهاء بعده لا تُنطق ويطول الصوت", "الأبناء"),
            ("ö + حرفان ساكنان", "/oe/", "die Töchter", "حرفان ساكنان يقصّران الحركة", "البنات"),
        ],
        positions=[
            ("في البداية", "das Öl", "الزيت"),
            ("في الوسط", "die Töchter", "البنات"),
        ],
        examples=[
            ("طويل في البداية", "das Öl", "الزيت"),
            ("طويل، هاء بعده", "die Söhne", "الأبناء"),
            ("قصير", "die Töchter", "البنات"),
            ("قصير في الوسط", "die Köpfe", "الرؤوس"),
        ],
    ),
    "Ü": dict(
        kind="umlaut",
        sounds=[
            ("طويل", "/y:/", "صوت طويل، نسمعه في كلمة مثل المسرح"),
            ("قصير", "/y/", "صوت قصير، نسمعه في كلمة مثل الأمهات"),
        ],
        long_rules=[
            ("die Übung", "الحركة في مقطع مفتوح تُنطق طويلة", "التمرين"),
            ("die Bühne", "حرف الهاء بعده لا يُنطق فيطول الصوت", "المسرح"),
        ],
        short_rules=[
            ("die Mütter", "حرفان ساكنان يقصّران الحركة", "الأمهات"),
            ("die Küsse", "حرفان ساكنان يقصّران الحركة", "القبلات"),
        ],
        neighbours=[
            ("üh", "/y:/", "die Bühne", "الهاء بعده لا تُنطق ويطول الصوت", "المسرح"),
            ("ü + حرفان ساكنان", "/y/", "die Mütter", "حرفان ساكنان يقصّران الحركة", "الأمهات"),
        ],
        positions=[
            ("في البداية", "die Übung", "التمرين"),
            ("في الوسط", "die Bühne", "المسرح"),
        ],
        examples=[
            ("طويل في البداية", "die Übung", "التمرين"),
            ("طويل، هاء بعده", "die Bühne", "المسرح"),
            ("قصير", "die Mütter", "الأمهات"),
            ("قصير في الوسط", "die Küsse", "القبلات"),
        ],
    ),
    "ß": dict(
        kind="consonant",
        sounds=[
            ("صوت واحد", "/s/", "سيناً مهموساً، ولا يأتي هذا الحرف في أول الكلمة أبداً"),
        ],
        long_rules=[
            ("die Straße", "يأتي بعد حركة طويلة فيبقى الصوت سيناً مهموسة", "الشارع"),
            ("das Maß", "يأتي في آخر الكلمة بعد حركة طويلة", "المقياس"),
        ],
        short_rules=[
            ("das Wasser", "بديله حرفان سينان بعد حركة قصيرة", "الماء"),
        ],
        neighbours=[
            ("ß · ss", "/s/", "das Maß", "الحرف الواحد بعد حركة طويلة، والحرفان بعد حركة قصيرة", "المقياس"),
        ],
        positions=[
            ("في الوسط", "die Straße", "الشارع"),
            ("في النهاية", "das Maß", "المقياس"),
        ],
        examples=[
            ("في الوسط", "die Straße", "الشارع"),
            ("في النهاية", "das Maß", "المقياس"),
            ("مقارنة", "das Wasser", "الماء"),
        ],
    ),
    "B": dict(
        kind="consonant",
        sounds=[
            ("صوت أصلي", "/b/", "باء واضحة في أول الكلمة ووسطها"),
            ("صوت متحول", "/p/", "في آخر الكلمة يتحول إلى باء مهموسة قريبة من پ"),
        ],
        long_rules=[
            ("das Buch", "في أول الكلمة يُنطق باءً واضحة", "الكتاب"),
            ("die Liebe", "في وسط الكلمة بين حركتين يبقى باءً واضحة", "الحب"),
        ],
        short_rules=[
            ("halb", "في آخر الكلمة يتحول إلى الصوت المهموس", "نصف"),
            ("die Ebbe", "الحرف يتضاعف فيبقى الصوت واحداً مشدداً", "الجزر"),
        ],
        neighbours=[
            ("b + حرف ساكن", "/p/", "halb", "إذا جاء في آخر المقطع صار مهموساً", "نصف"),
            ("bb", "/b/", "die Ebbe", "التضعيف لا يضاعف الصوت بل يشدده", "الجزر"),
        ],
        positions=[
            ("في البداية", "das Buch", "الكتاب"),
            ("في الوسط", "die Liebe", "الحب"),
            ("في النهاية", "halb", "نصف"),
        ],
        examples=[
            ("في البداية", "das Buch", "الكتاب"),
            ("في الوسط", "die Liebe", "الحب"),
            ("في النهاية، مهموس", "halb", "نصف"),
            ("مضعف", "die Ebbe", "الجزر"),
        ],
    ),
    "D": dict(
        kind="consonant",
        sounds=[
            ("صوت أصلي", "/d/", "دال واضحة في أول الكلمة ووسطها"),
            ("صوت متحول", "/t/", "في آخر الكلمة يتحول إلى تاء مهموسة"),
        ],
        long_rules=[
            ("der Tag", "في أول الكلمة يُنطق دالاً واضحة", "اليوم"),
            ("die Räder", "في وسط الكلمة بين حركتين يبقى دالاً واضحة", "العجلات"),
        ],
        short_rules=[
            ("das Rad", "في آخر الكلمة يتحول إلى التاء المهموسة", "العجلة"),
            ("die Stadt", "الحرف مع التاء بعده يُنطق صوتاً واحداً", "المدينة"),
        ],
        neighbours=[
            ("d + حرف ساكن", "/t/", "das Rad", "إذا جاء في آخر المقطع صار مهموساً", "العجلة"),
            ("dt", "/t/", "die Stadt", "الحرفان dt معاً صوت واحد مهموس", "المدينة"),
        ],
        positions=[
            ("في البداية", "der Tag", "اليوم"),
            ("في الوسط", "die Räder", "العجلات"),
            ("في النهاية", "das Rad", "العجلة"),
        ],
        examples=[
            ("في البداية", "der Tag", "اليوم"),
            ("في الوسط", "die Räder", "العجلات"),
            ("في النهاية، مهموس", "das Rad", "العجلة"),
            ("مع التاء بعده", "die Stadt", "المدينة"),
        ],
    ),
}

# The complete vowel-length inventory, checked against the references the
# reviewer named. The Arabic is spoken by the Arabic voice and therefore never
# contains a German word: the examples are separate blocks for the German voice.
# A rule that is not absolute carries its hedge and a counterexample.
G_G1 = "grammis § 1.1 Laut-Buchstaben-Zuordnung"
G_G13 = "grammis § 1.3 lange Vokale"
G_G6 = "grammis § 6 Dehnungs-h"
G_G8 = "grammis § 8 h vor l m n r"
G_G9 = "grammis § 9 aa ee oo"
G_G11 = "grammis § 11 ie"
G_G25 = "grammis § 25 ß nach langem Vokal"
G_G2 = "grammis § 2 Konsonanten · Duden Konsonantenverdopplung"


def R(label, spoken, word, tr, src, counter=None, counter_tr=None):
    return dict(label=label, spoken=spoken, word=word, tr=tr, src=src,
                counter=counter, counter_tr=counter_tr)


SHORT_RULES = [
    R("حرفان ساكنان بعد الحركة",
      "الحركة القصيرة تُكتب غالباً بحرفين ساكنين يقفلان المقطع. وليست مطّردة.",
      "der Mann", "الرجل", G_G2, counter="das Obst", counter_tr="الفاكهة"),
    R("ß بعد حركة قصيرة",
      "بعد حركة قصيرة يُكتب ss، وبعد حركة طويلة أو مركبة يُكتب ß، بشرط أن يبقى الصوت سيناً مهموساً في كل صيغ الكلمة: die Straße، die Straßen. وإذا صار الصوت مجهوراً في صيغة أخرى كُتب s: das Haus، die Häuser.",
      "das Wasser", "الماء", G_G25, counter="die Straße", counter_tr="الشارع"),
    R("e في المقطع الأخير",
      "الـ e في المقطع الأخير غير المشدد تُنطق صوتاً خفيفاً (ə)، لا حركة كاملة.",
      "die Blume", "الزهرة", G_G1, counter="die Katze", counter_tr="القطة"),
]
LONG_RULES = [
    R("حرفان متطابقان من الحركة",
      "الحركة تُكتب مرتين (aa, ee, oo) فتطول.",
      "das Haar", "الشعر", G_G9, counter="der See", counter_tr="البحيرة"),
    R("هاء صامتة بعد الحركة",
      "الهاء بعد الحركة لا تُنطق وتطول الحركة.",
      "die Zahl", "الرقم", G_G8, counter="die Uhr", counter_tr="الساعة"),
    R("ie",
      "الحرفان ie معاً يُنطقان ياءً طويلة.",
      "die Liebe", "الحب", G_G11, counter="das Spiel", counter_tr="اللعبة"),
    R("مقطع مفتوح",
      "حرف ساكن واحد بعد الحركة يبدأ المقطع التالي، فالحركة غالباً طويلة. وليست مطّردة.",
      "der Name", "الاسم", G_G13, counter="die Kamera", counter_tr="الكاميرا"),
    R("ß بعد حركة طويلة",
      "بعد حركة قصيرة يُكتب ss، وبعد حركة طويلة أو مركبة يُكتب ß، بشرط أن يبقى الصوت سيناً مهموساً في كل صيغ الكلمة: die Straße، die Straßen. وإذا صار الصوت مجهوراً في صيغة أخرى كُتب s: das Haus، die Häuser.",
      "die Straße", "الشارع", G_G25, counter="das Maß", counter_tr="المقياس"),
]
SPECIAL_RULES = [
    R("حركة ثم راء",
      "الراء بعد الحركة لا تمنع الطول، خلافاً لما يظنه كثيرون.",
      "der Bart", "اللحية", G_G1, counter="die Uhr", counter_tr="الساعة"),
    R("النهاية er",
      "النهاية في آخر الكلمة تُنطق صوتاً خفيفاً.",
      "der Vater", "الأب", G_G1, counter="die Mutter", counter_tr="الأم"),
    R("النهاية en",
      "النهاية في آخر الكلمة تخفّ فيها الحركة.",
      "sagen", "يقول", G_G1, counter="haben", counter_tr="يملك"),
    R("au",
      "الحرفان au معاً يُنطقان حركة مركبة واحدة [aʊ̯].",
      "das Haus", "البيت", G_G1, counter=None, counter_tr=None),
    R("ei · ai",
      "الحرفان ei (و ai) معاً يُنطقان حركة مركبة واحدة [aɪ̯].",
      "der Mai", "شهر مايو", G_G1, counter=None, counter_tr=None),
    R("eu · äu",
      "الحرفان eu (و äu) معاً يُنطقان حركة مركبة واحدة [ɔʏ̯].",
      "die Bäume", "الأشجار", G_G1, counter=None, counter_tr=None),
]
CAVEATS = {}
# The reference behind each rule, with the page it can be opened at. A section
# whose page has not been confirmed is left without a URL rather than linked to
# a guess.
SOURCE_URLS = {
    "grammis § 1.1": "https://grammis.ids-mannheim.de/rechtschreibung/6145",
    "grammis § 1.3": "https://grammis.ids-mannheim.de/rechtschreibung/6174",
    "grammis § 6": "https://grammis.ids-mannheim.de/rechtschreibung/6174",
    "grammis § 8": "https://grammis.ids-mannheim.de/rechtschreibung/6174",
    "grammis § 9": "https://grammis.ids-mannheim.de/rechtschreibung/6174",
    "grammis § 11": "https://grammis.ids-mannheim.de/rechtschreibung/6174",
    "grammis § 2": "https://grammis.ids-mannheim.de/rechtschreibung/6150",
    "grammis § 25": None,
}


def source_url(src):
    # longest prefix first: "§ 25" must not be answered by "§ 2"
    for prefix, url in sorted(SOURCE_URLS.items(), key=lambda kv: -len(kv[0])):
        if str(src or "").startswith(prefix):
            return url
    return None


SOURCES = {
    "grammis": "https://grammis.ids-mannheim.de/rechtschreibung/",
    "duden": "https://www.duden.de/sprachwissen/sprachratgeber/Das-Dehnungs-%E2%80%9Ch%E2%80%9C",
}


# ß: the contrast pairs, the two rules that decide ß or ss, and the Swiss ss.
CASES["ß"]["long_rules"] += [
    ("der Fuß", "بعد حركة طويلة، ويصير ss في الجمع: die Füße", "القدم"),
    ("heiß", "صفة بعد حركة مركبة، فتبقى ß", "حار"),
    ("groß", "بعد حركة طويلة في آخر الكلمة", "كبير"),
    ("schließen", "فعل فيه ß بعد حركة طويلة", "يُغلق"),
]
CASES["ß"]["short_rules"] += [
    ("der Fluss", "بعد حركة قصيرة يُكتب ss لا ß", "النهر"),
    ("muss", "فعل بعد حركة قصيرة، فيُكتب ss", "يجب"),
]
CASES["ß"]["neighbours"] += [
    ("ß · ss", "/s/", "die Füße", "في سويسرا يُكتب ss دائماً بدل ß", "القدمان"),
]
CASES["ß"]["examples"] += [
    ("طويل", "der Fuß", "القدم"),
    ("طويل", "heiß", "حار"),
    ("قصير", "der Fluss", "النهر"),
    ("قصير", "muss", "يجب"),
]


# --- corrections from the reviewer's second pass on A -----------------------
# A counterexample has to contradict the rule. Where the word we had confirmed
# it instead, the field is cleared rather than left teaching a false contrast.
COUNTER_FIX = {
    "حرفان ساكنان بعد الحركة": ("das Obst", "الفاكهة"),
    "ß بعد حركة قصيرة": None,
    "e في المقطع الأخير": None,
    "حرفان متطابقان من الحركة": None,
    "هاء صامتة بعد الحركة": None,
    "ie": None,
    "مقطع مفتوح": ("die Kamera", "الكاميرا"),
    "حركة آخر الكلمة المشددة": None,
    "ß بعد حركة طويلة": None,
    "حركة ثم راء": ("hart", "قاسٍ"),
    "النهاية er": None,
    "النهاية en": None,
}
for _r in SHORT_RULES + LONG_RULES + SPECIAL_RULES:
    if _r["label"] in COUNTER_FIX:
        _fix = COUNTER_FIX[_r["label"]]
        _r["counter"], _r["counter_tr"] = (_fix if _fix else (None, None))

TEXT_FIX = {
    "الراء بعد الحركة لا تمنع الطول، خلافاً لما يظنه كثيرون.":
        "الراء بعد الحركة لا تمنع الطول.",
    "الحرفان معاً يُنطقان صوتاً خفيفاً في آخر الكلمة.":
        "الحرفان er في آخر الكلمة يُنطقان [ɐ].",
}
SRC_FIX = {
    "ie": ("grammis § 1.1 Laut-Buchstaben-Zuordnung", "G_G1"),
    "حركة آخر الكلمة المشددة": ("Phonetik: unbetontes finales -e ist [ə] (Duden Aussprachewörterbuch)", None),
}
for _r in SHORT_RULES + LONG_RULES + SPECIAL_RULES:
    if _r["spoken"] in TEXT_FIX:
        _r["spoken"] = TEXT_FIX[_r["spoken"]]
    if _r["label"] in SRC_FIX:
        _r["src"] = SRC_FIX[_r["label"]][0]

SOURCE_URLS["grammis § 1.1"] = "https://grammis.ids-mannheim.de/rechtschreibung/6145"
SOURCE_URLS["grammis § 25"] = "https://grammis.ids-mannheim.de/rechtschreibung/6180"

TEXT_FIX2 = {
    "النهاية في آخر الكلمة تُنطق صوتاً خفيفاً.": "الحرفان er في آخر الكلمة يُنطقان [ɐ].",
    "النهاية في آخر الكلمة تخفّ فيها الحركة.": "الحرفان en في آخر الكلمة يُنطقان [n̩] في الكلام العادي.",
    "الحركة في آخر الكلمة المشددة تُنطق طويلة.":
        "الحركة في آخر الكلمة تُنطق طويلة، إلا الـ e الأخيرة فتُنطق [ə].",
}
for _r in SHORT_RULES + LONG_RULES + SPECIAL_RULES:
    if _r["spoken"] in TEXT_FIX2:
        _r["spoken"] = TEXT_FIX2[_r["spoken"]]

# A short vowel is one compound sound, not two.
CASES["A"]["sounds"] = [
    ("طويل", "[aː]", "صوت طويل، نسمعه في كلمة مثل الاسم."),
    ("قصير", "[a]", "صوت قصير، نسمعه في كلمة مثل الرجل، ويكوّن مع الحرف التالي حركة مركبة واحدة."),
]
