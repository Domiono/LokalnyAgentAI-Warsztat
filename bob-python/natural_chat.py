"""Non-tool conversation: identity and requested creative text."""
import re,unicodedata
DEFAULT_NAME="Bob"
def fold(s):return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c)).strip()
def identity_question(t):return bool(re.fullmatch(r"(?:(?:hej|czesc|witaj)[, ]+)?(?:bob(?:ie)?[, ]+)?(?:a |wiec )?(?:jak masz na imie|jak sie nazywasz|jakie masz imie|jak cie nazywac|jakie jest twoje imie)[ ?!.]*",fold(t)))
def named(t):
    m=re.fullmatch(r"(?i)(?:od teraz )?(?:nazywasz się|nazywasz sie|nazywaj się|nazywaj sie|masz na imię|masz na imie|nadaję ci imię|nadaje ci imie|twoje imię to|twoje imie to)\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?",t.strip())
    if not m:
        m=re.fullmatch(r"(?i)(?:zmień (?:swoje )?imię na|zmien (?:swoje )?imie na|nie nazywaj się już [^,]{1,30},\s*(?:zapamiętaj imię|od teraz nazywaj się)|nie nazywaj sie juz [^,]{1,30},\s*(?:zapamietaj imie|od teraz nazywaj sie))\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?",t.strip())
    if not m:return None
    n=m.group(1).strip()
    return n if 1<=len(n.split())<=2 else None
def writing(t):
    s=fold(t)
    return bool(re.match(r"^(?:(?:teraz|a|to|prosze)[, ]+)*(?:(?:czy )?(?:mozesz|moglbys|moglabys)\s+)?(?:napisz(?:esz|ac)?|opowiedz|uloz|wymysl|stworz|przygotuj|zredaguj)(?:\s+(?:mi|dla mnie))?(?:\s+na dobranoc)?\s+(?:(?:zwykl\w*|krotk\w*|dlug\w*|ladn\w*|ciekaw\w*|wesol\w*|smieszn\w*|now\w*|kolejn\w*|inn\w*|oryginaln\w*)\s+){0,3}(?:bajk\w*|basn\w*|opowiadani\w*|wiersz\w*|historie|zyczeni\w*|list\b|mail\b|e-mail\b|wiadomosc\b|tekst\b|esej\b|artykul\b|streszczeni\w*|opis\b)",s))

# Continuations are about a verified immediately previous creative text only.
def writing_followup(text,anchor):
    if not isinstance(anchor,dict) or anchor.get("kind")!="writing":return False
    s=fold(text).rstrip(" .?!")
    return bool(re.fullmatch(r"(?:(?:a|to|teraz|prosze)[, ]+)*(?:kontynuuj(?: (?:to|tekst|historie|bajke))?|ciag dalszy|co bylo dalej|co dalej|jeszcze jedna|jeszcze jeden|napisz (?:mi )?(?:jeszcze jedna|jeszcze jeden|kolejna|dluzsza|krotsza|inaczej|od nowa)|(?:skroc|rozwin|wydluz|przeredaguj|popraw|zmien)(?: (?:to|tekst|bajke|opowiadanie|historie|wiersz|opis|list))?|bardziej (?:szczegolowo|zabawnie|wesolo|naturalnie)|krocej|dluzej)",s))
