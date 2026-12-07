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
}
