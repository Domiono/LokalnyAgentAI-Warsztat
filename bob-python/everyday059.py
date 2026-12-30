"""Small Polish follow-ups over deterministic local tools. Never replays chat text."""
import re
from datetime import date, timedelta
from fractions import Fraction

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
_aliases("km/h", "km na godzine", "km/godz", "km/godzine")
_aliases("m/s", "m na sekunde", "m/sek", "m/sekunde")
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
_WHEN = r"(przedwczoraj|wczoraj|dzis(?:iaj)?|jutro|pojutrze)"
_ASK = (r"(?:(?:jaki|ktory) (?:(?:jest|byl|bedzie|mamy) )?dzien(?: tygodnia)?|"
        r"jaka (?:(?:jest|byla|bedzie) )?data|jaka mamy date)(?: jest| bedzie| byl| byla| mamy)? ")
_POINT = re.compile(_ASK + _WHEN)
_MIDDLE = re.compile(r"(?:jaki|ktory|jaka) (?:(?:jest|mamy|bedzie|byl|byla) )?" + _WHEN
                     + r"(?: jest| mamy| bedzie| byl| byla)? (?:dzien(?: tygodnia)?|data|date)")
_TODAY = re.compile(r"(?:(?:ktory|jaka dat[ae]|jaki dzien(?: tygodnia)?) (?:jest |mamy )?dzis(?:iaj)?(?: jest| mamy)?|"
                    r"jaka mamy date|jaki mamy dzien(?: tygodnia)?)")
_SMALL = "zero jeden dwa trzy cztery piec szesc siedem osiem dziewiec dziesiec jedenascie dwanascie".split()
_PERIOD = r"(?:([0-9]{1,6}|" + "|".join(_SMALL) + r") )?(dni|dzien|tygodni|tygodnie|tydzien)"
_IN = re.compile(_ASK + "za " + _PERIOD)
_AGO = re.compile(_ASK + _PERIOD + " temu")
_TO = r"ile dni (?:od dzis(?:iaj)? )?(?:zostalo |pozostalo )?do "
_FROM = r"ile dni (?:minelo |uplynelo )?od "
_UNTIL = re.compile(_TO + _DATE)
_SINCE = re.compile(_FROM + _DATE + r"(?: do dzis(?:iaj)?)?")
_YEAR = re.compile(r"(?:(" + _TO + "|a (?:ile dni )?do )|" + _FROM + r")([0-9]{1,2})(?: ("
                   + "|".join(_MONTHS) + r")|\.([0-9]{1,2}))")
_PENDING_YEAR = re.compile(r"y (do|od) ([0-9]{1,2}\.[0-9]{1,2})(?: ([0-9]{4}-[0-9]{2}-[0-9]{2}))?")
_SUPPLY_YEAR = re.compile(r"(?:w |w roku |rok |chodzi o |mam na mysli )?([0-9]{4})(?: roku| r)?")


def _days(n, unit):
    count = int(n or 1) * (7 if unit.startswith("ty") else 1)
    if count > 999999:
        raise ValueError("range")
    return count


def _calendar_result(command, when, evidence):
    answer = calendar058.run(command)
    if answer.startswith("1 dni "):
        answer = "1 dzień " + answer[6:]
    answer = answer.replace(": 1 dni.", ": 1 dzień.").replace(": -1 dni.", ": -1 dzień.")
    return answer, "d " + when.isoformat() + evidence


def _clock(s, anchor_date, today):
    """Resolve the device date once, only for an unambiguous date question."""
    until, since = _UNTIL.fullmatch(s), _SINCE.fullmatch(s)
    missing = _YEAR.fullmatch(s)
    if missing:
        relative = s.startswith("a ")
        if relative and not anchor_date:
            return None
        month = _MONTHS.index(missing[3])+1 if missing[3] else int(missing[4])
        day = int(missing[2])
        try:
            date(2000, month, day)  # allow 29 February, reject impossible dates
        except ValueError:
            return "Nieprawidłowa data kalendarzowa.", None
        direction = "do" if missing[1] else "od"
        context = f"y {direction} {day}.{month}"
        if relative:
            start = calendar058.parse(anchor_date)
            return f"Podaj też rok, żebym mógł policzyć dni od {start}.", context + f" {start}"
        return "Podaj też rok, żebym mógł obliczyć różnicę dat.", context
    point = _POINT.fullmatch(s) or _MIDDLE.fullmatch(s)
    if not point and anchor_date:
        point = re.fullmatch("a " + _WHEN, s)
    future, past = _IN.fullmatch(s), _AGO.fullmatch(s)
    if not (until or since or point or future or past or _TODAY.fullmatch(s)):
        return None
    try:
        current = today if today is not None else date.today()
        if until or since:
            start = current if until else calendar058.parse(since[1])
            end = current if since else calendar058.parse(until[1])
            answer, context = _calendar_result(f"Ile dni od {start} do {end}", end, f" r {start}")
            return f"Według zegara urządzenia dziś jest {current}. " + answer, context
        if future or past:
            period = future or past
            if not period[1] and period[2] not in ("dzien", "tydzien"):
                return None
            value = str(_SMALL.index(period[1])) if period[1] in _SMALL else period[1]
            days = _days(value, period[2]) * (-1 if past else 1)
            label = ("Za " + _day_text(days)) if future else (_day_text(-days) + " temu")
        else:
            days = {"przedwczoraj": -2, "wczoraj": -1, "jutro": 1, "pojutrze": 2}.get(
                point[1] if point else "", 0)
            label = point[1].capitalize() if point else ""
        if (days > 0 and (" byl " in s or " byla " in s)) or (days < 0 and " bedzie " in s):
            return None
        when = current + timedelta(days=days)
    except (ValueError, OverflowError):
        return ("Nieprawidłowa data kalendarzowa." if until or since
                else "Nieprawidłowa data lub wynik poza zakresem kalendarza."), None
    display = f"{when} ({calendar058.DAYS[when.weekday()]})."
    if not days:
        return "Według zegara urządzenia dziś jest " + display, f"d {current}"
    return f"{label} — {display} Według zegara urządzenia dziś jest {current}.", f"d {when} s {current}"


def _calendar(s, prev, today):
    if not any(x in s for x in ("dzien", "dni", "data", "tyg", "a ", "dzis", "jutro", "wczoraj")):
        return None
    s = _NAMED.sub(lambda m: f"{m[3]}-{_MONTHS.index(m[2])+1:02d}-{int(m[1]):02d}", s)
    d = prev[1] if prev and prev[0] == "d" else None
    day = _DAY.fullmatch(s) or (d and re.fullmatch(r"a " + _DATE, s))
    dates = _RANGE.fullmatch(s)
    until = d and re.fullmatch(r"a (?:ile dni )?do " + _DATE, s)
    offset = _AFTER.fullmatch(s)
    shift = d and _SHIFT.fullmatch(s)
    evidence = ""
    try:
        if day:
            when = calendar058.parse(day[1])
            command = f"Jaki dzień tygodnia {when}"
        elif dates or until:
            start = calendar058.parse(dates[1] if dates else d)
            when = calendar058.parse(dates[2] if dates else until[1])
            command = f"Ile dni od {start} do {when}"
            evidence = f" r {start}"
        elif offset or shift:
            rel = offset or shift
            if not rel[1] and rel[2] not in ("dzien", "tydzien"):
                return None
            n = _days(rel[1], rel[2])
            start = calendar058.parse(offset[4] if offset else d)
            after = rel[3] in ("po", "pozniej")
            when = start + timedelta(days=n if after else -n)
            command = f"Jaka data {n} dni {'po' if after else 'przed'} {start}"
            evidence = f" s {start}"
        else:
            return _clock(s, d, today)
    except (ValueError, OverflowError):
        return ("Nieprawidłowa data lub wynik poza zakresem kalendarza." if offset or shift
                else "Nieprawidłowa data kalendarzowa."), None
    return _calendar_result(command, when, evidence)


def _previous(value):
    if not isinstance(value, str) or len(value) > 64:
        return None
    parts = value.split(" ")
    if len(parts) in (2, 4) and parts[0] == "d" and re.fullmatch(_DATE, parts[1]):
        try:
            end = calendar058.parse(parts[1])
            if len(parts) == 4:
                if parts[2] not in ("r", "s") or not re.fullmatch(_DATE, parts[3]):
                    return None
                start = calendar058.parse(parts[3])
                if parts[2] == "s" and abs((end-start).days) > 999999:
                    return None
            return parts
        except ValueError:
            return None
    if (len(parts) == 4 and parts[0] in ("u", "n") and re.fullmatch(_NUMBER, parts[1])
            and parts[2] in _SYMBOLS and parts[3] in _SYMBOLS):
        return parts
    return None


_SYMBOLS = set(_UNITS.values())

# A question may supply one or two of the three conversion arguments.
# Store only validated operands, never text to be reinterpreted as a command.
_PARTIAL = re.compile(r"(?:przelicz|przeliczyc) (?:mi )?(.{1,110})")
_PAIR = re.compile(r" (?:na|w)(?= )")
_FILL_PREFIX = re.compile(r"^(?:chodzi o|mam na mysli|wynik w|to bedzie|to jest|to|a) ")
_HELP = re.compile(r"(?:nie rozumiem|o co chodzi|jak to podac|co mam wpisac|podaj przyklad|pokaz przyklad)")
_UNCLEAR = re.compile(r"(?:nie rozumiem(?: wyniku| tego| obliczen)?|wyjasnij (?:to )?prosciej|wytlumacz (?:to )?prosciej)")


def _fragment(text, target_first):
    """Keep a compound unit such as 'litry na godzinę' intact."""
    quantity = _quantity(text)
    if quantity:
        return *quantity, "?"
    if re.fullmatch(_NUMBER, text):
        return text, "?", "?"
    unit = _UNITS.get(text)
    if unit:
        return ("?", "?", unit) if target_first else ("?", unit, "?")
    if text.startswith(("na ", "w ")):
        unit = _UNITS.get(text.split(" ", 1)[1])
        if unit:
            return ("?", "?", unit) if target_first or text.startswith("na ") else ("?", unit, "?")
    for sep in _PAIR.finditer(text):
        a = text[:sep.start()]
        b = _UNITS.get(text[sep.end()+1:])
        if b and a in _UNITS:
            return "?", _UNITS[a], b
        if b and re.fullmatch(_NUMBER, a):
            return a, "?", b
    return None


def _pending(context):
    if not isinstance(context, str) or not context.startswith("c ") or len(context) > 64:
        return None
    parts = context.split(" ")
    if len(parts) != 5 or parts[1] not in ("u", "n") or parts[2:].count("?") not in (1, 2):
        return None
    value, source, target = parts[2:]
    if value != "?" and not re.fullmatch(_NUMBER, value):
        return None
    if any(symbol != "?" and symbol not in _SYMBOLS for symbol in (source, target)):
        return None
    if "?" not in (source, target) and not _compatible(source, target):
        return None
    return parts[1], (value, source, target)


def _compatible(source, target):
    a, b = phrase(source), phrase(target)
    return any(a in group and b in group for group in units058.GROUPS.values())


def _suggest(symbol):
    key = phrase(symbol)
    group = next(group for group in units058.GROUPS.values() if key in group)
    other = min(unit for unit in group if unit != key)
    return units058.LABEL.get(other, other)


def _ask(args, numeric, help_requested=False):
    value, source, target = args
    amount = value.replace(".", ",")
    a, b = [units058.LABEL.get(symbol, symbol) for symbol in (source, target)]
    if source == target == "?":
        question = f"Z jakiej jednostki i na jaką przeliczyć {amount}?"
        hint = "Podaj obie jednostki, np. „m na cm”."
    elif value == source == "?":
        question = f"Co mam przeliczyć na {b}?"
        hint = f"Podaj liczbę i jednostkę początkową, np. „2,5 {_suggest(b)}”."
    elif value == target == "?":
        question = f"Jaką wartość w {a} przeliczyć i na jaką jednostkę?"
        hint = f"Podaj liczbę i jednostkę docelową, np. „2,5 na {_suggest(a)}”."
    elif target == "?":
        question = f"Na jaką jednostkę przeliczyć {amount} {a}?"
        hint = f"Podaj jednostkę docelową, np. „na {_suggest(a)}”."
    elif source == "?":
        question = f"W jakiej jednostce jest {amount}? Wynik podam w {b}."
        hint = f"Podaj jednostkę początkową, np. „{_suggest(b)}”."
    else:
        # Both dimensions must agree even before a number has been supplied.
        if not _compatible(source, target):
            return "Nie można przeliczyć jednostek różnych wielkości.", None
        question = f"Jaką wartość w {a} mam przeliczyć na {b}?"
        hint = "Podaj samą liczbę, np. „2,5”."
    return (question + (" " + hint if help_requested else ""), "c " + ("n " if numeric else "u ") + " ".join(args))


def _clarify(s, request, context, explicit):
    start = _PARTIAL.fullmatch(request)
    if start:
        body = start[1].removesuffix(" na")
        fragment = _fragment(body, body.startswith("w "))
        return _ask(fragment, explicit) if fragment else None
    reverse = _TARGET_FIRST.fullmatch(request)
    if reverse and reverse[1] in _UNITS and re.fullmatch(_NUMBER, reverse[2]):
        return _ask((reverse[2], "?", _UNITS[reverse[1]]), explicit)
    pending = _pending(context)
    ask = _CONVERT.fullmatch(request)
    if ask and (ask[1] != request or (not pending and " na " in request)):
        quantity = _quantity(ask[1])
        if quantity:
            return _ask((*quantity, "?"), explicit)
    if not pending:
        return None
    mode, original = pending
    numeric = explicit or mode == "n"
    if _HELP.fullmatch(s):
        return _ask(original, numeric, True)
    if _NUMBER_ALONE.fullmatch(s) or _FULL_ALONE.fullmatch(s):
        return _ask(original, _NUMBER_ALONE.fullmatch(s) is not None)
    target_first = original[1] != "?" or request.startswith("wynik w ")
    fragment = _fragment(_FILL_PREFIX.sub("", request, count=1), target_first)
    if fragment is None:
        return None
    for i, (a, b) in enumerate(zip(original, fragment)):
        if "?" in (a, b):
            continue
        if i == 0:
            same = Fraction(a.replace(",", ".")) == Fraction(b.replace(",", "."))
        else:
            same = phrase(a) == phrase(b)
        if not same:
            # Conflicting partial values cannot silently replace earlier ones.
            question, preserved = _ask(original, numeric)
            return "To nie pasuje do wcześniejszych danych. " + question, preserved
    values = tuple(b if a == "?" else a for a, b in zip(original, fragment))
    if "?" in values:
        return _ask(values, numeric, values == original)
    answer = units058.run("Przelicz " + " ".join(values[:2]) + " na " + values[2])
    if not answer:
        return None
    if answer.startswith("Nie można przeliczyć"):
        question, preserved = _ask(original, numeric)
        return answer + " " + question, preserved
    return _for_output(answer, numeric, values)


_NUMERIC = (r"(?:(?:podaj|pokaz|napisz) )?(?:(?:tylko|wylacznie) (?:liczbe|liczba)"
            r"|sama liczbe|sama liczba|wynik bez jednostki)|odpowiedz (?:tylko |sama )?liczba")
_NUMBER_SUFFIX = re.compile(r"(?:[.,!?;:] *| +)(?:" + _NUMERIC + r")$")
_NUMBER_PREFIX = re.compile(r"^(?:" + _NUMERIC + r")[:,] +")
_NUMBER_ALONE = re.compile(r"(?:a |teraz |a teraz )?(?:" + _NUMERIC + r")")
_FULL_ALONE = re.compile(r"(?:a |teraz |a teraz )?(?:z jednostka|z jednostkami|pokaz pelne przeliczenie|pokaz cale przeliczenie)")
_FORMAT_ERROR = "Nie rozpoznaję jednostek. Podaj np. „Przelicz 180 l/h na l/min”."
_ONLY_VALUE = re.compile(r".+ = (-?[0-9]+(?:,[0-9]+)?) [^ ]+(?: \(zaokrąglono .+\))?\.")
_EXPLAIN = re.compile(
    r"(?:a )?(?:jak (?:to )?(?:licz|policz|oblicz|przelicz|wylicz)(?:yles|ylas)|"
    r"skad (?:ten |taki )?wynik|(?:pokaz|pokazac|wyjasnij|wyjasnic|rozpisz|rozpisac) (?:mi )?(?:te |ten )?"
    r"(?:obliczenia|wyliczenia|rachunek|wzor|wynik)|rozpisz (?:to )?krok po kroku)"
)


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


def _explain_units(prev):
    # Re-run the local unit calculator using only the validated prior tuple.
    # A model's answer and the visible chat are never a source of operands.
    _, value, source, target = prev
    result = units058.run(f"Przelicz {value} {source} na {target}")
    if not result or not _ONLY_VALUE.fullmatch(result):
        return None
    left, right = result.split(" = ")
    x, a = left.split()
    b = right.split()[1].rstrip(".")
    if a == b:
        return "Jednostka się nie zmienia. " + result
    compare = " ≈ " if "zaokrąglono" in right else " = "
    if a in ("°C", "°F", "K"):
        formulas = {
            ("°C", "°F"): f"{x} × 9 ÷ 5 + 32", ("°C", "K"): f"{x} + 273,15",
            ("°F", "°C"): f"({x} − 32) × 5 ÷ 9", ("°F", "K"): f"({x} − 32) × 5 ÷ 9 + 273,15",
            ("K", "°C"): f"{x} − 273,15", ("K", "°F"): f"({x} − 273,15) × 9 ÷ 5 + 32",
        }
        return f"Przeliczenie z {a} na {b}. " + formulas[(a, b)] + compare + right
    key, target_key = phrase(a), phrase(b)
    group = next((g for g in units058.GROUPS.values() if key in g and target_key in g), None)
    if not group:
        return None
    factor = Fraction(group[key]) / Fraction(group[target_key])
    n, d = factor.numerator, factor.denominator
    relation = f"{d} {a} = {n} {b}. "
    if n == d:
        return "Obie jednostki mają tę samą wartość. " + result
    operation = x + (f" × {n}" if n > 1 else "") + (f" ÷ {d}" if d > 1 else "")
    return relation + operation + compare + right


def _day_text(n):
    return str(n) + (" dzień" if abs(n) == 1 else " dni")


def _leaps(day):
    """Number of Gregorian leap days up to and including this date."""
    year = day.year - int((day.month, day.day) < (2, 29))
    return year // 4 - year // 100 + year // 400


def _explain_date(prev):
    end = calendar058.parse(prev[1])
    if len(prev) == 2:
        n = (end - date(2001, 1, 1)).days
        if not n:
            return "2001-01-01 to poniedziałek. To moja data odniesienia w kalendarzu gregoriańskim."
        weeks, remainder = divmod(abs(n), 7)
        direction = "później" if n >= 0 else "wcześniej"
        weekday = calendar058.DAYS[end.weekday()]
        return (f"2001-01-01 to poniedziałek. Data {end} wypada {_day_text(abs(n))} {direction}. "
                f"{abs(n)} = {weeks} × 7 + {remainder}. Wynik to {weekday}.")
    start = calendar058.parse(prev[3])
    delta = (end - start).days
    if prev[2] == "r":
        answer = f"{end} − {start} = {_day_text(delta)}. Nie doliczam dnia początkowego."
    else:
        answer = f"{start} {'+' if delta >= 0 else '−'} {_day_text(abs(delta))} = {end}."
    early, late = sorted((start, end))
    if _leaps(late) - _leaps(early) > int((late.month, late.day) == (2, 29)):
        answer += " Uwzględniłem 29 lutego."
    return answer


def run(text, previous=None, *, today=None):
    """Return (answer, new context) or None. Only use the immediate tool result."""
    s = phrase(text)
    if not s:
        return None
    if isinstance(previous, str) and previous.startswith("y ") and len(previous) <= 21:
        pending, year = _PENDING_YEAR.fullmatch(previous), _SUPPLY_YEAR.fullmatch(s)
        if pending and (year or _HELP.fullmatch(s) or re.fullmatch(r"[0-9]{1,3}", s)):
            try:
                sample = calendar058.parse(pending[2] + ".2000")
                start = None
                if pending[3]:
                    if pending[1] != "do":
                        return None
                    start = calendar058.parse(pending[3])
            except ValueError:
                return None
            if not year:
                marker = f"{sample.day:02d}.{sample.month:02d}"
                return f"Potrzebuję pełnego roku dla daty {marker}. Wpisz cztery cyfry.", previous
            if start:
                return _calendar(f"ile dni od {start} do {pending[2]}.{year[1]}", None, today)
            return _clock(f"ile dni {pending[1]} {pending[2]}.{year[1]}", None, today)
    prev = _previous(previous)
    if prev and (_EXPLAIN.fullmatch(s) or _UNCLEAR.fullmatch(s)):
        answer = _explain_date(prev) if prev[0] == "d" else _explain_units(prev)
        return (answer, previous) if answer else None
    request = _NUMBER_PREFIX.sub("", _NUMBER_SUFFIX.sub("", s))
    explicit = request != s
    if (request.startswith(("przelicz", "zamien", "ile ")) or " na " in request
            or isinstance(previous, str) and previous.startswith("c ")):
        clarification = _clarify(s, request, previous, explicit)
        if clarification:
            return clarification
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
    return _calendar(s, prev, today)
