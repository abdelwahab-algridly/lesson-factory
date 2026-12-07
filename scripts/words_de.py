"""Every German example goes out with its article, or, if it is not a noun,
in its basic form with the word type said in Arabic.

His rule: not "Apfel" but "der Apfel", not "Buch" but "das Buch". A verb shows
its infinitive, an adjective its basic form, and the Arabic says what it is.
"""

ARTICLE = {
    "Apfel": "der", "Äpfel": "die", "Ball": "der", "Baum": "der", "Beet": "das",
    "Bett": "das", "Bier": "das", "Box": "die", "Brücke": "die", "Buch": "das",
    "Bär": "der", "Computer": "der", "Elefant": "der", "Fisch": "der",
    "Frau": "die", "Garten": "der", "Haus": "das", "Hund": "der",
    "Häuser": "die", "Jahr": "das", "Junge": "der", "Kaffee": "der",
    "Katze": "die", "Kind": "das", "Kino": "das", "Kopf": "der",
    "König": "der", "Lampe": "die", "Liebe": "die", "Mann": "der",
    "Matsch": "der", "Milch": "die", "Mutter": "die", "Nacht": "die",
    "Name": "der", "Obst": "das", "Öl": "das", "Papier": "das",
    "Pferd": "das", "Pflanze": "die", "Pilz": "der", "Plan": "der",
    "Qualität": "die", "Quark": "der", "Quelle": "die", "Rad": "das",
    "Reise": "die", "Schule": "die", "Sohn": "der", "Sonne": "die",
    "Spiel": "das", "Sport": "der", "Stadt": "die", "Straße": "die",
    "System": "das", "Tag": "der", "Tante": "die", "Taxi": "das",
    "Text": "der", "Tisch": "der", "Typ": "der", "Übung": "die",
    "Uhr": "die", "Vater": "der", "Vogel": "der", "Wasser": "das",
    "Wein": "der", "Yoga": "das", "Zahl": "die", "Zeit": "die",
    "Zucker": "der", "Zug": "der",
}

# not nouns: the Arabic word for what kind of word it is
KIND = {
    "bitte": "تعبير", "circa": "ظرف", "dir": "ضمير", "du": "ضمير",
    "ein": "أداة", "frei": "صفة", "für": "حرف جر", "gehen": "فعل",
    "groß": "صفة", "gut": "صفة", "haben": "فعل", "heißen": "فعل",
    "ich": "ضمير", "ist": "فعل", "jung": "صفة", "lange": "ظرف",
    "lila": "صفة", "mein": "ضمير", "müde": "صفة", "neu": "صفة",
    "neun": "عدد", "nicht": "أداة نفي", "packen": "فعل", "Rot": "صفة",
    "sagen": "فعل", "schön": "صفة", "singen": "فعل", "spät": "صفة",
    "vier": "عدد", "warm": "صفة", "Danke": "تعبير", "Tschüss": "تحية",
    "Ja": "أداة", "Deutsch": "اسم لغة", "Celsius": "وحدة قياس",
}


def shown(word):
    """What goes on the card and into the German voice."""
    if word in ARTICLE:
        return "%s %s" % (ARTICLE[word], word)
    return word


def kind_ar(word):
    """The Arabic word type for a word that is not a noun, else ''."""
    return KIND.get(word, "")


def narration(word):
    """The Arabic line before the German is spoken."""
    k = kind_ar(word)
    return ("كلمة:" if not k else "%s:" % k)
