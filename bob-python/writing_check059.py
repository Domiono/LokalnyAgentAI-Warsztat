"""Check an explicit Polish word limit only in the local writing route.

At most one short correction request. A draft is never cut to fit the limit,
executed as a tool call or stored in the visible chat as a separate turn.
"""
import re
from typing import NamedTuple
import unicodedata

from natural_chat import fold, writing, writing_followup

RETRY_WORDS = 30
RETRY_QUERY = 1200
RETRY_DRAFT = 600
MAX_DISPLAY = 8000

_NUMBERS = {
    form: n
    for n, forms in enumerate((
        "jedno jeden jednym jednego", "dwa dwie dwoch", "trzy trzech", "cztery czterech",
        "piec pieciu", "szesc szesciu", "siedem siedmiu", "osiem osmiu",
        "dziewiec dziewieciu", "dziesiec dziesieciu", "jedenascie jedenastu",
        "dwanascie dwunastu", "trzynascie trzynastu", "czternascie czternastu",
        "pietnascie pietnastu", "szesnascie szesnastu", "siedemnascie siedemnastu",
        "osiemnascie osiemnastu", "dziewietnascie dziewietnastu", "dwadziescia dwudziestu",
    ), 1)
    for form in forms.split()
}
_NUMBER = "(?:[1-9][0-9]{0,2}|" + "|".join(_NUMBERS) + ")"
_MAXIMUM = r"(?:do|maksymalnie|maks\.?|max\.?|co najwyzej|najwyzej|nie wiecej niz|limit(?: to)?)"
_EXACT = r"(?:dokladnie|tylko|w|na|ma miec|napisz|uloz|odpowiedz|uzyj|uzywajac|podaj)"
_REQUEST = re.compile(
    r"(?:^|[ ,.!?])(?:(?:w |na )?(" + _MAXIMUM + r") |(?:w |na )?" + _EXACT + r" )?"
    + r"(" + _NUMBER + r") (?:slowach|slow|slowa|slowie|slowo)(?=$|[ ,.!?])"
)
_QUOTED = re.compile(r'„[^”]*”|“[^”]*”|«[^»]*»|"[^"]*"|\x60[^\x60]*\x60')
_AMBIGUOUS = re.compile(
    r"(?:^|[ ,.!?])(?:od " + _NUMBER + r" do|(?:mniej|wiecej) niz|co najmniej|minimum|okolo|"
    r"w przyblizeniu|pod tytulem|zatytulowan[a-z]*|kazd[a-z]*|nie (?:pisz|w|na|uzywaj|dokladnie)|zamiast|lub|albo)(?:[ ,.!?]|$)"
)
_CONNECTORS = frozenset("-‐‑'’")


class Limit(NamedTuple):
    words: int
    maximum: bool

    def accepts(self, n):
        return 0 < n <= self.words if self.maximum else n == self.words

    def target(self):
        return ("najwyżej " if self.maximum else "dokładnie ") + amount(self.words)


def amount(n):
    word = "słowo" if n == 1 else "słowa" if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else "słów"
    return f"{n} {word}"


def request(text):
    if not isinstance(text, str) or not text or len(text) > 8000:
        return None
    # Do not infer a constraint from a quoted passage or text to be rewritten.
    source = re.sub(r"(?i)\blimit\s*:\s*", "limit ", text, count=1)
    plain = " ".join(fold(_QUOTED.sub(" ", source.split(":", 1)[0])).split())
    plain = re.sub(r"\((" + _NUMBER + r" (?:slow|slowa|slowo))\)([.!?]*)$", r". \1\2", plain)
    plain = re.sub(r"^(?:(?:a|teraz|bob|bobie|prosze)[ ,]+){1,4}", "", plain)
    if _AMBIGUOUS.search(plain.replace("nie wiecej niz", "maksymalnie")):
        return None
    found = None
    for match in _REQUEST.finditer(plain):
        raw = match[2]
        prefix = plain[match.start():match.start(2)].strip(" ,.!?")
        # A bare number is a revision only when the entire request is short,
        # e.g. "5 słów." No match for "opowiedz historię pięciu słów".
        if not prefix:
            prior = plain[:match.start()].rstrip()
            if (prior and not prior.endswith((".", "?", "!", "–", "—"))) or plain[match.end():].strip(" .!?"):
                continue
        n = int(raw) if raw.isdigit() else _NUMBERS[raw]
        current = Limit(n, match[1] is not None)
        if found is not None and current != found:
            return None
        found = current
    return found


def count(text):
    """Keep compounds and numeric expressions such as 3,14, 16:00 and 1⁄2 together."""
    total = 0
    active = False
    for i, c in enumerate(text):
        if c.isalnum():
            if not active:
                total += 1
            active = True
        elif active and unicodedata.category(c).startswith("M"):
            continue
        elif active and i+1 < len(text) and c in _CONNECTORS and text[i+1].isalnum():
            continue
        elif active and i+1 < len(text) and c in ",.:/⁄" and text[i-1].isdecimal() and text[i+1].isdecimal():
            continue
        else:
            active = False
    return total


_NOTE = re.compile(
    r"(?:^|[ (])(?:dodano|usunieto|poprawiono|dopasowano|przeredagowano|"
    r"pierwsza wersja|nowa wersja to|tekst ma|oto poprawiona|liczba slow)(?:[ ,.:)]|$)"
    r"|(?:^|[ (])[0-9]{1,3} (?:slowo|slowa|slow|slowach)[).!?]*$"
)
_UNFINISHED = frozenset("a ale bo czy dla do i jak lub na nad o od oraz po pod przed przy u w z ze".split())


_DIRECT = re.compile(
    r"(?:^| )(?:opis|opisz|scharakteryzuj|zdanie o) (?!w |na |do |tylko |dokladnie )[a-z]{2,}(?:[ ,.!?]|$)"
)
_SPECIAL = re.compile(
    r"(?:^| )(?:to|ta|te|ten|tego|tych|moj[a-z]*|nasz[a-z]*|twoj[a-z]*|poprzedn[a-z]*|wczesniej|"
    r"bez|cyfr[a-z]*|liczb[a-z]*|nazwa|imie|dialog|list[a-z]*|wiersz[a-z]*|wiadomosc|kod[a-z]*|"
    r"w jezyku|po (?!polsku\b)[a-z]+|angielsk[a-z]*|niemieck[a-z]*)(?:[ ,.!?]|$)"
)
_SHAPE = re.compile(r"[A-Za-zĆŁÓŚŹŻćłóśźż][a-ząćęłńóśźż]{0,22}(?:,? [A-Za-zĆŁÓŚŹŻćłóśźż][a-ząćęłńóśźż]{0,22}){2,11}[.!?]")
_SENTENCE = re.compile(r"\b(?:zdanie|jednym zdaniem|w jednym zdaniu)\b")
_LIST = re.compile(r"[a-z]+(?:\s*[,;•]\s*[a-z]+){2,29}[.!?]?")
# The constrained decoder sometimes starts a filler fragment with a standalone
# or doubled ó. Check the original spelling, since folding converts ó into o.
# Preserve ordinary Polish forms such as ów, ósmy, ósemka and ówczesny.
_MALFORMED = re.compile(
    r"([^\W\d_]{1,4})\1\1|[Óó]ó|(?:^| )[Óó](?=[ ,.!?])|(?:^| )ó(?!w(?!iat)|sm|sem|cz)"
)


def word_list(text):
    """A plain enumeration can satisfy a request for keywords, but is a poor sentence."""
    return bool(_LIST.fullmatch(fold(text).strip(' \t\r\n"„”«»')))


def _sentence(query):
    return bool(_SENTENCE.search(" ".join(fold(query).split())))


def grammar(limit, query):
    """Fixed GBNF for a second attempt at a self-contained Polish description.

    User input is never interpolated into the grammar. Follow-ups, quotations
    and requests with other formatting constraints keep the conversational path.
    """
    if limit.maximum or not 3 <= limit.words <= 12 or len(query) > 240:
        return None
    plain = " ".join(fold(query).split())
    if not re.fullmatch(r"[a-z0-9 ,.!?()–—-]+", plain) or _SPECIAL.search(plain) or not _DIRECT.search(plain):
        return None
    if any(n != str(limit.words) for n in re.findall("[0-9]+", plain)):
        return None
    return ('root ::= " "? word' + ' sep word'*(limit.words-2) + ' sep final [.!?]\n'
            'sep ::= ","? " "\n'
            'word ::= [A-Za-zĆŁÓŚŹŻćłóśźż] [a-ząćęłńóśźż]{0,22}\n'
            'final ::= [A-Za-zĆŁÓŚŹŻćłóśźż] [a-ząćęłńóśźż]{1,22}\n')


def fresh(limit, query):
    return [
        {"role": "system", "content": "Przygotuj poprawioną odpowiedź. Użyj " + limit.target()
                                      + ". Napisz po polsku pełną myśl na zadany temat, bez komentarza."},
        {"role": "user", "content": query},
    ]


def usable(text, *, constrained_query=None):
    """Reject model commentary, a dangling conjunction or obvious generation loops.

    Grammar is never proof of meaning. The Polish-specific safeguards are for
    short, constrained revisions, not for foreign words in ordinary writing.
    """
    clean = fold(text)
    if _NOTE.search(clean):
        return False
    if constrained_query is None:
        return True
    if _sentence(constrained_query) and "," in clean:
        # A detached extra word or a list is a poor replacement for one sentence.
        if clean.count(",") > 1 or len(clean.rsplit(",", 1)[-1].split()) < 2:
            return False
    words = re.findall(r"[a-z]+", clean)
    if not _SHAPE.fullmatch(text) or not words or words[-1] in _UNFINISHED:
        return False
    if _MALFORMED.search(text):
        return False
    if any(len(w) == 1 and w not in "aiouwz" for w in words):
        return False
    longer = [w for w in words if len(w) > 3]
    return len(set(longer)) == len(longer) and all(a != b for a, b in zip(words, words[1:]))


def correction(limit, query, draft, actual):
    difference = abs(limit.words - actual)
    action = "Dodaj " if actual < limit.words else "Usuń "
    edit = action + amount(difference) + ". " if difference else ""
    return [
        {"role": "system", "content": "Jesteś redaktorem. Popraw długość tekstu, zachowując temat i styl. "
                                      "Podaj tylko gotowy tekst, bez tytułu i komentarza."},
        {"role": "user", "content": query},
        {"role": "assistant", "content": draft},
        {"role": "user", "content": f"Tekst ma {amount(actual)}. {edit}Napisz {limit.target()}."},
    ]


def _fits(value, maximum):
    return len(value.encode("utf-16-le", errors="surrogatepass")) <= maximum * 2


_OLD_LIMIT = re.compile(
    r"(?i)(?<!\w)(?:w|na|do|maksymalnie|dok[lł]adnie)\s+(?:[a-ząćęłńóśźż]+|[0-9]{1,3})\s+"
    r"s[lł]ow(?:o|ie|a|ach)?(?!\w)"
)


def continuation(query, limit, messages):
    """Carry the topic through a few explicit length-only revisions.

    Read only contiguous writing pairs already present in the filtered model
    context. Keep the original display history and any unrelated topics intact.
    """
    writing_anchor = {"kind": "writing"}
    if (limit is None or limit.words > RETRY_WORDS or writing(query)
            or not writing_followup(query, writing_anchor) or not messages
            or messages[-1].get("role") != "user"):
        return None
    for i in range(len(messages)-3, max(-1, len(messages)-9), -2):
        user, reply = messages[i], messages[i+1]
        if user.get("role") != "user" or reply.get("role") != "assistant":
            return None
        original = user.get("content", "")
        if not writing(original):
            if writing_followup(original, writing_anchor) and request(original):
                continue
            return None
        prior = request(original)
        if prior is None or grammar(prior, original) is None:
            return None
        # Positions refer to NFC text, never to a folded copy with expanded ligatures.
        source = unicodedata.normalize("NFC", original)
        suffix = ("w maksymalnie " if limit.maximum else "w ") + str(limit.words)
        suffix += " słowie" if limit.words == 1 else " słowach"
        revised, replacements = _OLD_LIMIT.subn(suffix, source)
        if replacements == 1 and request(revised) == limit:
            return revised
        return None
    return None


def checked(query, limit, messages, write, constrained=None):
    revised_query = continuation(query, limit, messages)
    if revised_query:
        query = revised_query
        latest = messages[-1]
        content = latest["content"] + "\nZachowaj temat. " + query
        messages = messages[:-1] + [{**latest, "content": content}]
    draft = write(messages)
    if limit is None:
        return draft
    if not isinstance(draft, str) or not draft.strip():
        raise ValueError("Model nie zwrócił gotowego tekstu.")
    if not _fits(draft, MAX_DISPLAY):
        return "Odpowiedź była za długa, żeby pokazać ją w całości. Nie przycinam tekstu."
    actual = count(draft)
    sentence = _sentence(query)
    enumerated = sentence and word_list(draft)
    good = usable(draft) and not enumerated
    if good and limit.accepts(actual):
        return draft
    best, size = (draft, actual) if good else ("", 0)
    if (limit.words <= RETRY_WORDS and _fits(query, RETRY_QUERY) and _fits(draft, RETRY_DRAFT)):
        rule = grammar(limit, query) if constrained is not None else None
        try:
            if rule:
                revised = constrained(fresh(limit, query), grammar=rule)
            else:
                revised = write(correction(limit, query, draft, actual))
        except (ValueError, RuntimeError, OSError, KeyError, IndexError):
            revised = ""
        if (isinstance(revised, str) and revised.strip() and _fits(revised, MAX_DISPLAY)
                and not (sentence and word_list(revised))
                and usable(revised, constrained_query=query if rule else None)):
            revised_size = count(revised)
            if limit.accepts(revised_size):
                return revised
            if not rule and revised_size and (not size or abs(revised_size-limit.words) < abs(size-limit.words)):
                best, size = revised, revised_size
    if not size and enumerated:
        return "Nie uzyskałem pełnego zdania. Model podał wyliczenie."
    if not size:
        return f"Nie uzyskałem samodzielnego tekstu o długości {limit.target()}."
    notice = f"Nie dotrzymałem limitu. Miało być {limit.target()}. Tekst ma {amount(size)}."
    response = notice + "\n\n" + best
    return response if _fits(response, MAX_DISPLAY) else notice
