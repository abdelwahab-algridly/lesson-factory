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


PLURAL = {
    "Apfel": "die Äpfel", "Äpfel": "die Äpfel", "Ball": "die Bälle", "Baum": "die Bäume",
    "Beet": "die Beete", "Bett": "die Betten", "Bier": "die Biere", "Blume": "die Blumen",
    "Box": "die Boxen", "Brücke": "die Brücken", "Buch": "die Bücher", "Bär": "die Bären",
    "Computer": "die Computer", "Elefant": "die Elefanten", "Fisch": "die Fische",
    "Frau": "die Frauen", "Garten": "die Gärten", "Haus": "die Häuser", "Hund": "die Hunde",
    "Häuser": "die Häuser", "Jahr": "die Jahre", "Junge": "die Jungen", "Kaffee": "die Kaffees",
    "Kamera": "die Kameras", "Katze": "die Katzen", "Kind": "die Kinder", "Kino": "die Kinos",
    "Kopf": "die Köpfe", "König": "die Könige", "Lampe": "die Lampen", "Liebe": "die Lieben",
    "Mann": "die Männer", "Matsch": "die Matsche", "Milch": "die Milch", "Mutter": "die Mütter",
    "Nacht": "die Nächte", "Name": "die Namen", "Obst": "das Obst", "Öl": "die Öle",
    "Oma": "die Omas", "Papier": "die Papiere", "Pferd": "die Pferde", "Pflanze": "die Pflanzen",
    "Pilz": "die Pilze", "Plan": "die Pläne", "Qualität": "die Qualitäten", "Quark": "die Quarks",
    "Quelle": "die Quellen", "Rad": "die Räder", "Reise": "die Reisen", "Schule": "die Schulen",
    "See": "die Seen", "Sohn": "die Söhne", "Sonne": "die Sonnen", "Spiel": "die Spiele",
    "Sport": "die Sporte", "Stadt": "die Städte", "Straße": "die Straßen", "System": "die Systeme",
    "Tag": "die Tage", "Tante": "die Tanten", "Taxi": "die Taxis", "Text": "die Texte",
    "Tisch": "die Tische", "Typ": "die Typen", "Übung": "die Übungen", "Uhr": "die Uhren",
    "Vater": "die Väter", "Vogel": "die Vögel", "Wasser": "die Wasser", "Wein": "die Weine",
    "Yoga": "das Yoga", "Zahl": "die Zahlen", "Zeit": "die Zeiten", "Zucker": "die Zucker",
    "Zug": "die Züge", "Haar": "die Haare", "Maß": "die Maße", "Wald": "die Wälder",
    "Matratze": "die Matratzen", "Geschenk": "die Geschenke", "Tasche": "die Taschen",
    "Mitte": "die Mitten", "Bart": "die Bärte", "Art": "die Arten", "Kälte": "die Kälten",
    "Ebbe": "die Ebben", "Stadt": "die Städte", "Rad": "die Räder", "Weg": "die Wege",
    "Reh": "die Rehe", "Meer": "die Meere", "Zeit": "die Zeiten", "Mai": "",
    "Leute": "die Leute", "Esel": "die Esel", "Igel": "die Igel", "Tiger": "die Tiger",
    "Ofen": "die Öfen", "Boot": "die Boote", "Kuh": "die Kühe", "Ufer": "die Ufer",
    "Bruder": "die Brüder", "Sonne": "die Sonnen", "Quelle": "die Quellen",
    "Käse": "die Käse", "Zahn": "die Zähne", "Mädchen": "die Mädchen", "Ärger": "der Ärger",
    "Haus": "die Häuser", "Kopf": "die Köpfe", "Sohn": "die Söhne", "Töchter": "die Töchter",
    "Küsse": "die Küsse", "Mütter": "die Mütter", "Bühne": "die Bühnen", "Straße": "die Straßen",
}

# Plurals for the example nouns the letter lessons use. A noun with no common
# plural (die Liebe) stays absent on purpose: the word list then shows the word
# alone instead of inventing a form.
PLURAL.update({
    "Boot": "die Boote", "Haar": "die Haare", "Maß": "die Maße", "Meer": "die Meere",
    "Rad": "die Räder", "Reh": "die Rehe", "Taxi": "die Taxis", "Wasser": "die Wasser",
    "Öl": "die Öle", "Bruder": "die Brüder", "Kopf": "die Köpfe", "Käse": "die Käse",
    "Mann": "die Männer", "Name": "die Namen", "Ofen": "die Öfen", "Sohn": "die Söhne",
    "Tag": "die Tage", "Tiger": "die Tiger", "Tisch": "die Tische", "Weg": "die Wege",
    "Bühne": "die Bühnen", "Ebbe": "die Ebben", "Kuh": "die Kühe", "Küsse": "die Küsse",
    "Mitte": "die Mitten", "Mutter": "die Mütter", "Quelle": "die Quellen",
    "Stadt": "die Städte", "Straße": "die Straßen", "Uhr": "die Uhren",
    "Zahl": "die Zahlen", "Zeit": "die Zeiten", "Übung": "die Übungen",
    "Köpfe": "die Köpfe", "Räder": "die Räder", "Söhne": "die Söhne", "Zähne": "die Zähne",
    "Liebe": "",
})


# Plural forms used as headwords, with the singular they come from. The data
# shows the singular instead of a dash, because a plural headword is not a noun
# without a plural.
SINGULAR = {"Bäume": "der Baum", "Häuser": "das Haus", "Füße": "der Fuß",
            "Köpfe": "der Kopf", "Räder": "das Rad", "Söhne": "der Sohn",
            "Zähne": "der Zahn", "Äpfel": "der Apfel", "Mütter": "die Mutter",
            "Töchter": "die Tochter", "Küsse": "der Kuss"}


def singular_of(word):
    w = str(word or "").strip()
    for art in ("der ", "die ", "das "):
        if w.startswith(art):
            w = w[len(art):]
            break
    return SINGULAR.get(w)


def plural(word):
    """The plural of a noun, "—" when it has no used plural, None for a word
    that is not a noun (adjective, verb). Never a copy of the singular and
    never a form nothing supports."""
    w = str(word or "").strip()
    is_noun = False
    for art in ("der ", "die ", "das "):
        if w.startswith(art):
            w = w[len(art):]
            is_noun = True
            break
    if not is_noun:
        return None
    if w in SINGULAR:
        return None
    p = PLURAL.get(w)
    if not p:
        return "—"
    if p.split()[-1] == w:
        return "—"
    return p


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
