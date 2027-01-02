"""Conservative comparisons of the quotes retained by a single research run.

Input indexes identify up to three sources or nine in a bundle. Never inspect
titles, search snippets or page instructions, or quote free text in warnings.
"""
from decimal import Decimal
import re

# A single unsigned number and an explicit, identical unit. Do not equate
# decimal and binary sizes or confuse megabits (Mb) with megabytes (MB).
_MEASURE = re.compile(
    r"(?<!\S)([0-9]{1,9}(?:[.,][0-9]{1,2})?) ?"
    r"(KiB|MiB|GiB|KB|MB|GB|TB|MHz|GHz|Hz|fps|FPS|ms|s|kg|km|zł|PLN|%)"
    r"(?=$|[ .,!?;:])"
)


# Never present a shortened unsigned amount after a sign or comparison.
_MODIFIED = re.compile(r"(?:[-+−±∓~≈<>≤≥]|[0-9] ?[–—]|(?<!\w)(?:minus|plus)) ?$", re.IGNORECASE)


def modified(prefix):
    return _MODIFIED.search(prefix[-12:]) is not None


def _quote(raw):
    if not isinstance(raw, str) or not 30 <= len(raw) <= 350:
        return None
    line = " ".join(raw.split())
    if len(line) < 30 or line.count(" ") < 4:
        return None
    return line


# For additional explicit unit types, scan a complete numeric + unit token
# first, then reuse the existing exact scalar parser. This avoids prefix
# ambiguities from applying the table's full-cell regex as a substring regex.
_EXPLICIT_TOKEN = re.compile(r"(?<!\S)([0-9][0-9.,]*) ([\w%]+)(?=$|[ .,!?;:])")
_QUALIFIED = re.compile(r"(?:\b(?:około|ok\.|approx\.?|approximately|roughly|minimum|maximum|min\.|max\.|at least|at most|co najmniej|co najwyżej|od|do)\s*)$", re.IGNORECASE)
def _explicit_measure(line):
    import table_schema075
    matches=list(_EXPLICIT_TOKEN.finditer(line))
    if len(matches)!=1:return None
    m=matches[0];before,after=line[:m.start()],line[m.end():]
    if (modified(before) or _QUALIFIED.search(before)
            or after.lstrip().startswith(("/", "⁄", "∕"))
            or any(c.isdigit() for c in before+after)):return None
    # In prose both 1,000 and 1.000 can mean grouping or decimals.
    # Keep only integer or one/two decimal digits; explicit table cells differ.
    if not re.fullmatch(r"[0-9]+(?:[.,][0-9]{1,2})?", m.group(1)):return None
    value=table_schema075.value(m.group())
    if value is None:return None
    number,unit=value
    return (before,unit,after),number,m.group()

def _measure(line):
    m = _MEASURE.search(line)
    if not m:
        return _explicit_measure(line)
    before, after = line[:m.start()], line[m.end():]
    # Other digits can indicate a range, thousands separator, model or date.
    # Skip such cases instead of comparing different contexts.
    if (modified(before) or _QUALIFIED.search(before)
            or after.lstrip().startswith(("/", "⁄", "∕"))
            or any(c.isdigit() for c in before + after)):
        return None
    amount, unit = m.groups()
    return (before, unit, after), Decimal(amount.replace(",", ".")), amount + " " + unit


def _repeat(i, j):
    return (f"[S{i}] i [S{j}] zawierają ten sam fragment. "
            "Powtórzenie nie daje niezależnego potwierdzenia.\n")


def _difference(i, a, j, b):
    return (f"Źródła różnią się podaną wartością. [S{i}] {a}, [S{j}] {b}. "
            "Sprawdź datę i kontekst obu stron.\n")


def pair_summary(i, left, j, right):
    """Only compare the one or two original citations from each named source."""
    repeated = changed = equal = ambiguous = ""
    a = [line for line in map(_quote, left[:2]) if line]
    b = [line for line in map(_quote, right[:2]) if line]
    if set(a).intersection(b):
        repeated = _repeat(i, j)
    values_a = list(filter(None, map(_measure, a)))
    values_b = list(filter(None, map(_measure, b)))
    for key, amount, label in values_a:
        other = [value for value in values_b if value[0] == key]
        if not other:
            continue
        if len(other) > 1 or sum(x[0] == key for x in values_a) > 1:
            ambiguous = ("W jednym odczycie jest kilka wartości w tym samym opisie. "
                         "Pomijam je przy porównaniu.\n")
        elif amount != other[0][1]:
            changed = changed or _difference(i, label, j, other[0][2])
        elif label != other[0][2] and not equal:
            equal = f"Ta sama wartość w różnym zapisie. [S{i}] {label}, [S{j}] {other[0][2]}.\n"
    return (changed + repeated + equal + ambiguous).strip() or (
        "Nie rozpoznałem powtórzonego fragmentu ani porównywalnych liczb w tym samym opisie. "
        "Nie mogę rozstrzygnąć, czy te źródła się zgadzają.")


def summary(quotes, *, bundled=False):
    """Report one repeated passage and one changed value, if applicable."""
    seen, amounts = {}, {}
    repeated = changed = ""
    for i, raw in enumerate(quotes[:9 if bundled else 3], 1):
        line = _quote(raw)
        if not line:
            continue
        if line in seen:
            if not repeated:
                repeated = _repeat(seen[line], i)
            continue
        seen[line] = i
        value = _measure(line)
        if value and not changed:
            key, number, label = value
            earlier, previous, first = amounts.setdefault(key, (i, number, label))
            if previous != number:
                changed = _difference(earlier, first, i, label)
    return repeated + changed
