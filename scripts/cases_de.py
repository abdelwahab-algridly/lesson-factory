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
            ("طويل", "/a:/", "صوت طويل، نسمعه في كلمة مثل الاسم"),
            ("قصير", "/a/", "صوت قصير، نسمعه في كلمة مثل الرجل"),
        ],
        long_rules=[
            ("das Haar", "الحرف يتضاعف فيطول الصوت", "الشعر"),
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
            ("das Geschenk", "المقطع غير المشدد يقصّر الحركة", "الهدية"),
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
            ("طويل في الوسط", "der Weg", "الطريق"),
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
            ("ie", "/i:/", "das Kino", "إذا جاءت الهاء بعده طال الصوت", "السينما"),
            ("ig", "/ich/", "der König", "آخر الكلمة يصير صوتاً رقيقاً كالهمس", "الملك"),
            ("isch", "/isch/", "der Fisch", "السين والشين بعده تصيران صوتاً واحداً", "السمكة"),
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
            ("und", "الكلمة القصيرة المغلقة تقصّر الحركة", "و"),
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
}
