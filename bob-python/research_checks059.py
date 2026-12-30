"""Conservative comparisons of the quotes retained by a single research run.

Input indexes correspond to [S1] through [S3]. Never inspect titles, search
snippets or page instructions, and never reproduce free text in a warning.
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


def _measure(line):
    m = _MEASURE.search(line)
    if not m:
        return None
    before, after = line[:m.start()], line[m.end():]
    # Other digits can indicate a range, thousands separator, model or date.
    # Skip such cases instead of comparing different contexts.
    if (modified(before) or after.lstrip().startswith(("/", "⁄", "∕"))
            or any(c.isdigit() for c in before + after)):
        return None
    amount, unit = m.groups()
    return (before, unit, after), Decimal(amount.replace(",", ".")), amount + " " + unit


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
                repeated = (f"[S{seen[line]}] i [S{i}] zawierają ten sam fragment. "
                            "Powtórzenie nie daje niezależnego potwierdzenia.\n")
            continue
        seen[line] = i
        value = _measure(line)
        if value and not changed:
            key, number, label = value
            earlier, previous, first = amounts.setdefault(key, (i, number, label))
            if previous != number:
                changed = (f"Źródła różnią się podaną wartością. "
                           f"[S{earlier}] {first}, [S{i}] {label}. "
                           "Sprawdź datę i kontekst obu stron.\n")
    return repeated + changed
