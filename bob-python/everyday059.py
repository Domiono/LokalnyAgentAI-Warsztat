"""Small Polish follow-ups over deterministic local tools. Never replays chat text."""
import re
from datetime import timedelta

from natural_chat import fold
import calendar058
import units058

# Preserve case-sensitive SI names BEFORE folding Polish and normalising ² and ³.
_CASE = re.compile(r"(?<![A-Za-z])(?:mPa|mW|ML)(?![A-Za-z])")
_POLITE = re.compile(
    r"(?:(?:hej|czesc|witaj|dzien dobry)[ ,]+)?(?:bob(?:ie)?[ ,]+)?"
    r"(?:(?:prosze|poprosze)[ ,]+)?"
    r"(?:(?:czy )?(?:mozesz|moglbys|moglabys|dasz rade) (?:mi )?)?"
    r"(?:(?:powiedz|powiedziec|sprawdz|sprawdzic|oblicz|obliczyc)(?:[ ,]+mi)?[ ,]+)?"
)


def phrase(text):
    if not isinstance(text, str) or not text or len(text) > 240:
        return ""
    if any(ord(c) < 32 or ord(c) == 127 for c in text):
        return ""
    text = _CASE.sub(lambda m: {"mPa": "millipa", "mW": "milliw", "ML": "_ml_"}[m[0]], text)
    s = re.sub(" +", " ", fold(text)).rstrip(" .!?")
    return re.sub(r"[, ]+prosze$", "", _POLITE.sub("", s, count=1))


_UNITS = {symbol: symbol for group in units058.GROUPS.values() for symbol in group}


def _aliases(symbol, *names):
    for name in names:
        _UNITS[name] = symbol


for symbol, prefix in (("mm", "mili"), ("cm", "centy"), ("m", ""), ("km", "kilo")):
    for ending, square, cube in (
        ("metr", "kwadratowy", "szescienny"),
        ("metry", "kwadratowe", "szescienne"),
        ("metrow", "kwadratowych", "szesciennych"),
        ("metrach", "kwadratowych", "szesciennych"),
        ("metra", "kwadratowego", "szesciennego"),
    ):
        word = prefix + ending
        _aliases(symbol, word)
        _aliases(symbol + "2", word + " " + square)
        if symbol in ("m", "cm"):
            _aliases(symbol + "3", word + " " + cube)
        if symbol == "km":
            _aliases("km/h", word + " na godzine")
        if symbol == "m":
            _aliases("m/s", word + " na sekunde")
            _aliases("m3/h", word + " " + cube + " na godzine")

for symbol, base in (
    ("g", "gram"), ("kg", "kilogram"), ("mg", "miligram"), ("l", "litr"),
    ("ml", "mililitr"), ("bar", "bar"), ("W", "wat"), ("kW", "kilowat"),
    ("MW", "megawat"), ("mW", "miliwat"), ("Pa", "paskal"), ("kPa", "kilopaskal"),
    ("MPa", "megapaskal"), ("mPa", "milipaskal"), ("ha", "hektar"),
):
    for ending in ("", "y", "a", "ow", "ach"):
        word = base + ("e" if ending == "y" and base.endswith("paskal") else ending)
        _aliases(symbol, word)
        if symbol == "l":
            _aliases("l/min", word + " na minute", word + "/minute", word + "/min")
            _aliases("l/h", word + " na godzine", word + "/godzine", word + "/h")

_aliases("l/h", "l na godzine", "l/godz", "l/godzine")
_aliases("l/min", "l na minute", "l/minute")
_aliases("m3/h", "m3 na godzine", "m3/godz")
_aliases("h", "godzina", "godzine", "godziny", "godzin", "godzinach", "godz")
_aliases("min", "minuta", "minute", "minuty", "minut", "minutach")
_aliases("s", "sekunda", "sekunde", "sekundy", "sekund", "sekundach", "sek")
_aliases("d", "dzien", "dni", "dnia", "dniach", "doba", "doby", "dob", "dobach")
_aliases("t", "tona", "tone", "tony", "ton", "tonach")
for ending in ("stopien", "stopnie", "stopni", "stopnia", "stopniach"):
    _aliases("°C", ending + " celsjusza", ending + " c")
    _aliases("°F", ending + " fahrenheita", ending + " f")
_aliases("K", "kelwin", "kelwiny", "kelwinow", "kelwinach")

_NUMBER = r"-?[0-9]{1,9}(?:[.,][0-9]{1,6})?"
_QUANTITY = re.compile(r"(" + _NUMBER + r") ?([a-z°][a-z0-9°/ ]{0,47})")
_CONVERT = re.compile(r"(?:(?:przelicz|przeliczyc|zamien|zamienic|ile to|ile to jest|ile to bedzie|ile wynosi) (?:mi )?)?(" + _NUMBER + r" ?[a-z°][a-z0-9°/ ]{0,105})")
_TARGET_FIRST = re.compile(r"ile ([a-z°][a-z0-9°/ ]{0,47}) (?:to|ma|maja|jest w|bedzie w|wynosi) (.*)")
_SEPARATOR = re.compile(r" (?:to ile|ile to|to bedzie ile|to jest ile|na|w)(?= )")


def _quantity(text):
    m = _QUANTITY.fullmatch(text)
    if m and m[2] in _UNITS:
        return m[1], _UNITS[m[2]]


def _conversion(s, prev):
    m = _TARGET_FIRST.fullmatch(s)
    if m and m[1] in _UNITS:
        q = _quantity(m[2])
        if q:
            return (*q, _UNITS[m[1]])
    m = _CONVERT.fullmatch(s)
    if m:
        body = m[1]
        # Look up BOTH units. "litrów na minutę na litry na godzinę" contains 3 "na".
        for sep in _SEPARATOR.finditer(body):
            q = _quantity(body[:sep.start()])
            target = _UNITS.get(body[sep.end()+1:])
            if q and target:
                return (*q, target)
    if not prev or prev[0] not in ("u", "n"):
        return None
    _, number, source, target = prev
    m = re.fullmatch(r"(?:a |to |a teraz |teraz )?(?:ile to |ile to bedzie |ile to jest )?(?:w|na) (.+)", s)
    if m and m[1] in _UNITS:
        return number, source, _UNITS[m[1]]
    m = re.fullmatch(r"(?:a dla|a teraz|a gdyby bylo|a) (.+)", s)
    if m:
        if re.fullmatch(_NUMBER, m[1]):
            return m[1], source, target
        q = _quantity(m[1])
        if q:
            return (*q, target)
    return None


_MONTHS = ("stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca",
           "lipca", "sierpnia", "wrzesnia", "pazdziernika", "listopada", "grudnia")
_NAMED = re.compile(r"(?<![a-z0-9])([0-9]{1,2}) (" + "|".join(_MONTHS) + r") ([0-9]{4})(?: roku| r)?(?![a-z0-9])")
_DATE = r"([0-9]{4}-[0-9]{2}-[0-9]{2}|[0-9]{1,2}\.[0-9]{1,2}\.[0-9]{4})"
_DAY = re.compile(r"(?:(?:w )?(?:jaki|ktory) (?:to )?dzien(?: tygodnia)?(?: przypada| wypada| bedzie| byl)?|co to za dzien(?: tygodnia)?) " + _DATE)
_RANGE = re.compile(r"(?:ile (?:jest |minie |uplynie )?dni (?:od|miedzy|jest od|jest miedzy)|liczbe dni od) " + _DATE + r" (?:do|a|i) " + _DATE)
_AFTER = re.compile(r"(?:jaka (?:bedzie )?data |jaki (?:bedzie )?dzien )?([0-9]{1,6}) (dni|dzien|tygodni|tygodnie|tydzien) (po|przed) " + _DATE)
_SHIFT = re.compile(r"(?:a )?(?:co bedzie |jaka data |jaki dzien )?(?:([0-9]{1,6}) )?(dni|dzien|tygodni|tygodnie|tydzien) (pozniej|wczesniej)")


def _days(n, unit):
    count = int(n or 1) * (7 if unit.startswith("ty") else 1)
    if count > 999999:
        raise ValueError("range")
    return count


def _calendar(s, prev):
    if not any(x in s for x in ("dzien", "dni", "data", "tyg", "a ")):
        return None
    s = _NAMED.sub(lambda m: f"{m[3]}-{_MONTHS.index(m[2])+1:02d}-{int(m[1]):02d}", s)
    d = prev[1] if prev and prev[0] == "d" else None
    day = _DAY.fullmatch(s) or (d and re.fullmatch(r"a " + _DATE, s))
    dates = _RANGE.fullmatch(s)
    until = d and re.fullmatch(r"a (?:ile dni )?do " + _DATE, s)
    offset = _AFTER.fullmatch(s)
    shift = d and _SHIFT.fullmatch(s)
    try:
        if day:
            when = calendar058.parse(day[1])
            command = f"Jaki dzień tygodnia {when}"
        elif dates or until:
            start = calendar058.parse(dates[1] if dates else d)
            when = calendar058.parse(dates[2] if dates else until[1])
            command = f"Ile dni od {start} do {when}"
        elif offset or shift:
            rel = offset or shift
            if not rel[1] and rel[2] not in ("dzien", "tydzien"):
                return None
            n = _days(rel[1], rel[2])
            start = calendar058.parse(offset[4] if offset else d)
            after = rel[3] in ("po", "pozniej")
            when = start + timedelta(days=n if after else -n)
            command = f"Jaka data {n} dni {'po' if after else 'przed'} {start}"
        else:
            return None
    except (ValueError, OverflowError):
        return ("Nieprawidłowa data lub wynik poza zakresem kalendarza." if offset or shift
                else "Nieprawidłowa data kalendarzowa."), None
    answer = calendar058.run(command)
    if answer.startswith("1 dni "):
        answer = "1 dzień " + answer[6:]
    return answer, "d " + when.isoformat()


def _previous(value):
    if not isinstance(value, str) or len(value) > 64:
        return None
    parts = value.split(" ")
    if len(parts) == 2 and parts[0] == "d" and re.fullmatch(_DATE, parts[1]):
        try:
            calendar058.parse(parts[1])
            return parts
        except ValueError:
            return None
    if (len(parts) == 4 and parts[0] in ("u", "n") and re.fullmatch(_NUMBER, parts[1])
            and parts[2] in _SYMBOLS and parts[3] in _SYMBOLS):
        return parts
    return None


_SYMBOLS = set(_UNITS.values())


_NUMERIC = (r"(?:(?:podaj|pokaz|napisz) )?(?:(?:tylko|wylacznie) (?:liczbe|liczba)"
            r"|sama liczbe|sama liczba|wynik bez jednostki)|odpowiedz (?:tylko |sama )?liczba")
_NUMBER_SUFFIX = re.compile(r"(?:[.,!?;:] *| +)(?:" + _NUMERIC + r")$")
_NUMBER_PREFIX = re.compile(r"^(?:" + _NUMERIC + r")[:,] +")
_NUMBER_ALONE = re.compile(r"(?:a |teraz |a teraz )?(?:" + _NUMERIC + r")")
_FULL_ALONE = re.compile(r"(?:a |teraz |a teraz )?(?:z jednostka|z jednostkami|pokaz pelne przeliczenie|pokaz cale przeliczenie)")
_FORMAT_ERROR = "Nie rozpoznaję jednostek. Podaj np. „Przelicz 180 l/h na l/min”."
_ONLY_VALUE = re.compile(r".+ = (-?[0-9]+(?:,[0-9]+)?) [^ ]+(?: \(zaokrąglono .+\))?\.")


def _for_output(answer, numeric, conversion):
    value, source, target = conversion
    match = _ONLY_VALUE.fullmatch(answer)
    if not match:
        # Incompatible dimensions or invalid temperature. Never extract numbers
        # from diagnostics, chat history or the model.
        return answer, None
    if numeric and match[1] == "0" and "zaokrąglono" in answer:
        return "Wynik po zaokrągleniu byłby zerem. Wybierz mniejszą jednostkę.", None
    mode = "n" if numeric else "u"
    return (match[1] if numeric else answer), f"{mode} {value} {source} {target}"


def run(text, previous=None):
    """Return (answer, new context) or None. Only use the immediate tool result."""
    s = phrase(text)
    if not s:
        return None
    prev = _previous(previous)
    request = _NUMBER_PREFIX.sub("", _NUMBER_SUFFIX.sub("", s))
    explicit = request != s
    previous_units = prev and prev[0] in ("u", "n")
    if previous_units and (_NUMBER_ALONE.fullmatch(s) or _FULL_ALONE.fullmatch(s)):
        conversion = prev[1:]
        numeric = _NUMBER_ALONE.fullmatch(s) is not None
    else:
        conversion = _conversion(request, prev)
        numeric = explicit or bool(previous_units and prev[0] == "n" and
                                   _conversion(request, None) is None)
    if conversion:
        value, source, target = conversion
        answer = units058.run(f"Przelicz {value} {source} na {target}")
        if answer:
            return _for_output(answer, numeric, conversion)
    if explicit and request.startswith(("przelicz ", "przeliczyc ")) and re.search(r"[0-9]", request):
        return _FORMAT_ERROR, None
    return _calendar(s, prev)
