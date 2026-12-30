"""Non-tool conversation: identity and requested creative text."""
import re,unicodedata
DEFAULT_NAME="Bob"
def fold(s):return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c)).strip()
_IDENTITY = re.compile(
    r"(?:(?:hej|czesc|witaj)[, ]+)?(?:bob(?:ie)?[, ]+)?(?:prosze[, ]+)?(?:a |wiec )?"
    r"(?:jak (?:ty )?masz na imie|jak (?:ty )?sie nazywasz|jakie masz imie|jak cie nazywac|jakie jest twoje imie)[ ?!.]*"
)


def identity_question(t):
    return isinstance(t, str) and len(t) <= 160 and bool(_IDENTITY.fullmatch(" ".join(fold(t).split())))


def named(t):
    m=re.fullmatch(r"(?i)(?:od teraz )?(?:nazywasz się|nazywasz sie|nazywaj się|nazywaj sie|masz na imię|masz na imie|nadaję ci imię|nadaje ci imie|twoje imię to|twoje imie to)\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?",t.strip())
    if not m:
        m=re.fullmatch(r"(?i)(?:zmień (?:swoje )?imię na|zmien (?:swoje )?imie na|nie nazywaj się już [^,]{1,30},\s*(?:zapamiętaj imię|od teraz nazywaj się)|nie nazywaj sie juz [^,]{1,30},\s*(?:zapamietaj imie|od teraz nazywaj sie))\s+([A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż -]{0,29})[!.]?",t.strip())
    if not m:return None
    n=m.group(1).strip()
    return n if 1<=len(n.split())<=2 else None


# Recognise the requested output, not incidental words in its subject. In
# particular, "Napisz funkcję zwracającą tekst" remains a programming request.
_POLITE = re.compile(
    r"^(?:(?:hej|czesc|witaj|bob|bobie|teraz|a|to|prosze) ){0,5}"
    r"(?:(?:czy )?(?:mozesz|moglbys|moglabys|dasz rade|zechcesz|pomoz mi) )?"
    r"(?:(?:mi|dla mnie|prosze) )?"
)
_WRITE = re.compile(
    r"^(?:napisz|napiszesz|napisac|opowiedz|opowiedziec|uloz|ulozyc|wymysl|wymyslic|"
    r"stworz|stworzyc|przygotuj|przygotowac|zredaguj|zredagowac|przeredaguj|sformuluj) "
)
_COUNT = (
    r"(?:[1-9][0-9]{0,2}|jedno|jedna|jeden|jednym|jednej|dwa|dwie|dwoch|trzy|trzech|"
    r"cztery|czterech|piec|pieciu|szesc|szesciu|siedem|siedmiu|osiem|osmiu|dziewiec|"
    r"dziewieciu|dziesiec|dziesieciu|jedenascie|jedenastu|dwanascie|dwunastu|trzynascie|"
    r"trzynastu|czternascie|czternastu|pietnascie|pietnastu|szesnascie|szesnastu|"
    r"siedemnascie|siedemnastu|osiemnascie|osiemnastu|dziewietnascie|dziewietnastu|"
    r"dwadziescia|dwudziestu|kilka|kilku|pare|paru)"
)
_LENGTH = (r"(?:(?:w|do|na) )?(?:(?:tylko|maksymalnie|dokladnie|co najwyzej|najwyzej|nie wiecej niz) )?" + _COUNT
           + r" (?:slowach|slowie|slowo|slow|slowa|zdaniu|zdaniach|zdan|zdania|zdanie)")
_MODIFIER = re.compile(
    r"^(?:(?:w|na|do|nie wiecej niz|co najwyzej) " + _COUNT + r" (?:slowach|slowie|slow|slowa|slowo|zdaniu|zdaniach)|"
    r"(?:mi|dla mnie|prosze|na dobranoc|po polsku|tylko|dokladnie|jeszcze|bardzo|"
    r"do|maksymalnie|co najwyzej|najwyzej|nie wiecej niz|krotko|zwiezle|troche|lub|albo|i|prosto)|"
    r"(?:zwykl|krotk|dlug|ladn|ciekaw|wesol|smieszn|now|kolejn|inn|oryginaln|"
    r"prost|zwiezl|zabawn|formaln|nieformaln|uprzejm|zrozumial|reklamow|"
    r"spokojn|przyjazn|rzeczow|profesjonaln|kreatywn|grzeczn|neutraln|naturaln)[a-z]{0,6}|"
    + _COUNT + r") "
)
_OUTPUT = re.compile(
    r"^(?:(?:slowo|slowa|slow)(?=$|[.]| (?:o|na temat|opisujace|dotyczace) )|"
    r"zdanie|zdania|zdan|bajk[a-z]*|basn[a-z]*|opowiadani[a-z]*|historyjk[a-z]*|"
    r"wiersz[a-z]*|historie|zyczeni[a-z]*|list|mail|e-mail|maila|e-maila|sms|"
    r"wiadomosc|tekst|esej|artykul|streszczeni[a-z]*|opis|poradnik|notatke|"
    r"haslo reklamowe|slogan|zaproszenie|ogloszenie|podziekowanie|odpowiedz na (?:mail|maila|e-mail|e-maila|wiadomosc)|"
    r"podpis pod zdjeciem|dialog|akapit|akapity|akapitow|opowiesc|podsumowanie|recenzje)"
    r"(?=$| |\. |\.$)"
)
_WRITE_DESTINATION = re.compile(
    r"(?:^| )(?:do pliku|w pliku|zapisz w|zapisz jako|zapisz do|wstaw do pliku|"
    r"i (?:zapisz|uruchom|wykonaj|wyslij|opublikuj|skomituj)|wiersz[a-z]* (?:kodu|polecen|w kodzie|[0-9]+))(?= |$)"
)
_REVISION = re.compile(
    r"(?:(?:jeszcze|poprosze|prosze|napisz|odpowiedz|przepisz|zrob|to|bardziej|ale) ){0,4}"
    r"(?:krocej|zwiezlej|dluzej|prosciej|inaczej|formalnie|swobodnie|naturalnie|"
    r"szczegolowo|zabawnie|wesolo|bez wstepu|bez naglowka|od nowa|"
    r"(?:(?:krocej|zwiezlej|skroc(?: to)?|zmien (?:tekst|tresc) na|stresc to) )?" + _LENGTH + r")"
    r"(?: prosze)?"
)
_DESCRIBE = re.compile(
    r"(?:opisz|scharakteryzuj) .{1,160} (?:w|na|do|tylko|dokladnie|maksymalnie) " + _LENGTH
)
_SOURCE = re.compile(
    r"[/\\.@]|(?:^| )(?:to|ten|te|ta|plik[a-z]*|kod[a-z]*|funkcj[a-z]*|narzedzi[a-z]*|aplikacj[a-z]*|"
    r"komend[a-z]*|zadani[a-z]*|tekstur[a-z]*|obraz[a-z]*|zdjec[a-z]*|model[a-z]*|projekt[a-z]*|"
    r"wynik[a-z]*|github[a-z]*|internet[a-z]*|link[a-z]*|stron[a-z]*|dzis|dzisiaj|aktualn[a-z]*)(?: |$)"
)
_CONTINUE = re.compile(
    r"(?:kontynuuj(?: (?:to|tekst|historie|bajke|opowiadanie))?|ciag dalszy|co bylo dalej|"
    r"co dalej|jeszcze jedna|jeszcze jeden|napisz (?:mi )?(?:jeszcze jedna|jeszcze jeden|"
    r"kolejna|dluzsza|krotsza)|(?:skroc|rozwin|wydluz|przeredaguj|popraw|zmien)"
    r"(?: (?:to|tekst|bajke|opowiadanie|historie|wiersz|opis|list|zdanie|wiadomosc))?)"
)


def _writing_body(text):
    if not isinstance(text, str) or not text or len(text) > 8000:
        return ""
    clean = re.sub(r"[\s,:;!?]+", " ", fold(text)).strip(" .")
    return _POLITE.sub("", clean, count=1)


def writing(text):
    body = _writing_body(text)
    if not body or _WRITE_DESTINATION.search(body):
        return False
    verb = _WRITE.match(body)
    if not verb:
        # A second sentence may specify the length. Preserve dots inside filenames.
        description = body.replace(". ", " ")
        if _DESCRIBE.fullmatch(description) and not _SOURCE.search(description):
            return True
        return bool(re.match(r"^(?:opisz|stresc|sparafrazuj) (?:mi )?(?:ten |te |ponizszy )?(?:tekst|zdanie|wiadomosc|akapit)(?: |$)", body))
    rest = body[verb.end():]
    if verb[0] in ("napisz ", "napiszesz ", "napisac ") and re.match(r"^(?:mi )?(?:cos )?o ", rest):
        return True
    # Consume bounded, individual words, avoiding nested regex repetition.
    for _ in range(10):
        if rest.startswith("o ") and verb[0] in ("napisz ", "napiszesz ", "napisac "):
            return True
        if _OUTPUT.match(rest):
            return True
        mod = _MODIFIER.match(rest)
        if not mod:
            break
        rest = rest[mod.end():]
    return False


def writing_followup(text, anchor):
    if not isinstance(anchor, dict) or anchor.get("kind") != "writing":
        return False
    body = _writing_body(text).replace(". ", " ")
    return bool(_REVISION.fullmatch(body) or _CONTINUE.fullmatch(body))
