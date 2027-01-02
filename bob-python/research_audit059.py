"""Local review of a numbered research answer. No search, page read or LLM."""
from typing import NamedTuple, Optional
import re
import unicodedata

import capture_time053
from natural_chat import fold
import public_web
import research_checks059
import source_links053


class Request(NamedTuple):
    index: Optional[int] = None  # None asks for an audit. 0 indicates an invalid quote request.
    quote: str = ""
    pair: tuple = ()

    def history(self):
        # A pasted passage may itself contain page instructions. Keep it out of
        # the conversation history passed to a model on subsequent turns.
        if self.pair:
            if 0 in self.pair:
                return "Porównaj wiarygodność dwóch źródeł."
            return f"Porównaj wiarygodność źródeł S{self.pair[0]} i S{self.pair[1]}."
        if self.index is None:
            return "Oceń wiarygodność źródeł."
        label = f" S{self.index}" if self.index else ""
        return f"Sprawdź cytat{label} (treść pomijam w historii)."


_REVIEW = re.compile(
    r"(?:(?:prosze|teraz) )?(?:(?:ocen|sprawdz) (?:wiarygodnosc|niezaleznosc) "
    r"(?:tych |zapisanych |odczytanych )?zrodel|"
    r"czy (?:te )?zrodla sa (?:wiarygodne|niezalezne)|czy moge ufac tym zrodlom)"
)
_NUMBER = r"(s[0-9]{1,2}|\[s[0-9]{1,2}\])"
_TWO = _NUMBER + r" (?:i|oraz|z) " + _NUMBER
_PAIR = re.compile(
    r"(?:(?:prosze|teraz) )?(?:(?:(?:ocen|sprawdz|porownaj) (?:wiarygodnosc|niezaleznosc|zgodnosc) "
    r"(?:zrodel )?|(?:porownaj|zestaw) (?:zapisane |odczytane )?zrodla )" + _TWO
    + r"|czy (?:zrodla )?" + _TWO + r" (?:sie zgadzaja|zgadzaja sie|mowia to samo|"
    r"sa (?:niezalezne|wiarygodne|zgodne)))"
)
_PREFIX = r"(?:(?:prosze|teraz) )?(?:sprawdz|zweryfikuj) cytat"
_QUOTE = re.compile(_PREFIX + r" (?:w zrodle |ze zrodla )?(?:s([1-9])|\[s([1-9])\])")
_PAIRS = {'"': '"', "„": "”", "“": "”", "«": "»"}
_USAGE = ("Wpisz np. „Sprawdź cytat S1: Program wymaga co najmniej 4 GB”. "
          "Podaj 12–350 znaków z jednego fragmentu. Zachowaj wielkość liter, polskie znaki i interpunkcję.")


def _literal(raw):
    if not isinstance(raw, str) or len(raw) > 1024:
        return ""
    text = " ".join(unicodedata.normalize("NFC", raw).split())
    if not 12 <= len(text) <= 350 or " " not in text or not any(c.isalnum() for c in text):
        return ""
    if any(unicodedata.category(c) in ("Cc", "Cf", "Cs") for c in text):
        return ""
    return text


def request(text):
    if not isinstance(text, str):
        return None
    prefix, sep, body = text.strip().partition(":")
    head = " ".join(fold(prefix).split()).rstrip(" .!?")
    if not sep and _REVIEW.fullmatch(head):
        return Request()
    if not sep:
        pair = _PAIR.fullmatch(head)
        if pair:
            values = [value.strip("[]")[1:] for value in pair.groups() if value]
            return Request(pair=tuple(int(n) if len(n) == 1 else 0 for n in values))
    if not re.match(_PREFIX + r"\b", head):
        return None
    match = _QUOTE.fullmatch(head)
    if not sep or not match:
        return Request(0)
    body = body.strip()
    if body[:1] in _PAIRS and body[-1:] == _PAIRS[body[0]] and len(body) >= 2:
        body = body[1:-1]
    return Request(int(match[1] or match[2]), _literal(body))


def quoted(row):
    """Only indexed body evidence counts. Other saved excerpts can be metadata."""
    if not isinstance(row, dict) or row.get("kind") != "web":
        return []
    parts = row.get("excerpts")
    indexes = row.get("citation_indexes")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 32:
        return []
    if not isinstance(indexes, list) or not 1 <= len(indexes) <= 3:
        return []
    if not all(type(i) is int and 0 <= i < len(parts) for i in indexes):
        return []
    if len(set(indexes)) != len(indexes):
        return []
    selected = [_literal(parts[i]) for i in indexes]
    return selected if all(selected) else []


def passages(row):
    """Body paragraphs available for follow-up queries. Citations stay first.

    Old captures may only mark the original answer. Never infer additional
    body passages from titles, descriptions or unmarked excerpts.
    """
    primary = quoted(row)
    if not primary or "body_indexes" not in row:
        return primary
    indexes = row["body_indexes"]
    parts = row["excerpts"]
    if (not isinstance(indexes, list) or not 1 <= len(indexes) <= len(parts)
            or not all(type(i) is int and 0 <= i < len(parts) for i in indexes)
            or sorted(set(indexes)) != indexes
            or not set(row["citation_indexes"]).issubset(indexes)):
        return primary
    extra = [_literal(parts[i]) for i in indexes if i not in row["citation_indexes"]]
    return list(dict.fromkeys(primary + [part for part in extra if part]))


def _sources(anchor):
    if not isinstance(anchor, dict) or anchor.get("kind") != "research":
        return []
    urls, rows = anchor.get("sources"), anchor.get("read_sources")
    limit = 9 if anchor.get("research_bundle") is True else 3
    if not isinstance(urls, list) or not isinstance(rows, list) or not 1 <= len(urls) == len(rows) <= limit:
        return []
    if any(not isinstance(url, str) or len(url) > 800 or
           not re.fullmatch(r"https://[A-Za-z0-9._~%:/-]+", url) for url in urls):
        return []
    if len(source_links053.verified(anchor)) != len(urls):
        return []
    seen, verified = set(), []
    for row in rows:
        key = public_web.validate(row["url"])
        if key in seen:
            return []
        seen.add(key)
        verified.append((key[0].removeprefix("www."), row, passages(row)))
    return verified


_RANGE = re.compile(r" ?[-–—] ?[0-9]")
_RATIO = re.compile(r" ?[/⁄∕] ?[a-zA-Z]")
_WITH_UNIT = re.compile(r"[0-9] ?[a-zA-Z]{1,5}$")


def _joined(text, at, direction):
    """Disallow splitting words, identifiers and signed or decimal amounts."""
    outside = at + direction
    if not 0 <= outside < len(text):
        return False
    inner, outer = text[at], text[outside]
    if inner.isalnum() or inner == "_":
        if outer.isalnum() or outer == "_" or unicodedata.category(outer).startswith("M"):
            return True
    another = outside + direction
    farther = text[another] if 0 <= another < len(text) else ""
    if inner.isalnum() and outer in "/⁄∕" and farther.isalnum():
        return True  # e.g. 4 GB cut from 4 GB/s
    if (direction == 1 and inner.isalpha() and _RATIO.match(text, outside)
            and _WITH_UNIT.search(text[:outside])):
        return True
    if inner.isdecimal():
        if direction == -1 and (outer in ".," or research_checks059.modified(text[:at])):
            return True
        if direction == 1 and (outer in "%‰‱°" or (outer == " " and farther and farther in "%‰‱°")
                               or _RANGE.match(text, outside)):
            return True
        if outer in ".,:/ '’–—-" and farther.isdecimal():
            return True
    if inner in ".,:/" and outer.isdecimal():
        other = at - direction
        if 0 <= other < len(text) and text[other].isdecimal():
            return True  # a quote ending in "4." inside "4.5"
    return False


def contains(text, quote):
    """Literal comparison after NFC and whitespace folding. Never cross rows."""
    if not quote:
        return False
    start = text.find(quote)
    while start >= 0:
        if not _joined(text, start, -1) and not _joined(text, start + len(quote) - 1, 1):
            return True
        start = text.find(quote, start + 1)
    return False


def _review(sources):
    hosts = {host for host, _, _ in sources}
    if len(sources) == 1:
        summary = "Mam jeden odczyt. Brakuje drugiego źródła do porównania."
    elif len(hosts) == 1:
        summary = "Wszystkie odczyty pochodzą z jednej witryny. Brakuje niezależnego potwierdzenia."
    else:
        summary = "Widzę więcej niż jedną domenę. Te witryny mogą mieć wspólnego wydawcę."
    out = [summary]
    quotes = [parts[0] if parts else None for _, _, parts in sources]
    flags = research_checks059.summary(quotes, bundled=True).strip()
    if flags:
        out.append(flags)
    for i, (host, row, _) in enumerate(sources, 1):
        out.append(f"[S{i}] {host} • {capture_time053.label(row)}")
    if None in quotes:
        out.append("W części zapisów brak oznaczeń cytatów. Pominąłem je przy porównaniu treści.")
    out.append("Czas odczytu nie określa daty publikacji. Sprawdź autora, datę i źródło danych."
               " Korzystam tylko z zapisanych odczytów.")
    return "\n".join(out)


def _compare_pair(sources, pair):
    first, second = pair
    if first == second or not 1 <= first <= 9 or not 1 <= second <= 9:
        return "Podaj dwa różne numery od S1 do S9, np. „Porównaj wiarygodność S1 i S2”."
    if max(pair) > len(sources):
        return "W ostatnim zestawieniu nie ma obu wskazanych źródeł. Sprawdź ich numery."
    a, b = sources[first-1], sources[second-1]
    left, right = quoted(a[1]), quoted(b[1])
    out = [f"Porównuję zapisane źródła [S{first}] i [S{second}] bez pobierania stron.",
           "Obie strony pochodzą z jednej witryny. Brakuje niezależnego potwierdzenia."
           if a[0] == b[0] else "Nazwy domen są różne. Witryny mogą mieć wspólnego wydawcę."]
    import table_comparison075
    table_report=table_comparison075.report(first,a[1],second,b[1])
    if left and right:
        out.append(research_checks059.pair_summary(first, left, second, right))
    elif table_report:
        out.append("Nie ma cytatów z akapitów. Korzystam tylko z zapisanych tabel.")
    else:
        out.append("Brakuje oznaczeń cytatów. Nie porównuję treści na podstawie tytułów lub opisów.")
    if table_report:out.append(table_report)
    for number, (_, row, _), citations in ((first, a, left), (second, b, right)):
        out.extend([f"[S{number}] {row['url']}", capture_time053.label(row)])
        out.extend(f"• „{line}”" for line in citations)
    out.append("Czas odczytu nie określa daty publikacji. Sprawdź autora i pochodzenie danych.")
    return "\n".join(out)


def _only_previous(anchor):
    """Keep earlier rounds available for an explicit summary, never as current citations."""
    if (not isinstance(anchor, dict) or anchor.get("kind") != "research"
            or anchor.get("sources") != [] or anchor.get("read_sources") != []
            or "research_bundle" in anchor or "research_direct" in anchor):
        return False
    turn = anchor.get("research_round")
    rows = anchor.get("research_all")
    if (type(turn) is not int or turn not in (2, 3) or not isinstance(rows, list)
            or not 1 <= len(rows) <= (3 if turn == 2 else 9)):
        return False
    import web_search
    try:
        web_search.check_query(anchor.get("research_query"))
    except ValueError:
        return False
    # Require the list of previously seen URLs to match all earlier captures
    # in the same order, including their original body citation indexes.
    previous = _sources({"kind": "research", "research_bundle": True,
                         "sources": anchor.get("research_seen"), "read_sources": rows})
    return bool(previous) and all(parts for _, _, parts in previous)


def result(anchor, item):
    """Return answer and validated context for further local follow-ups."""
    sources = _sources(anchor)
    keep = anchor if sources or _only_previous(anchor) else None
    if item.index is not None and not item.quote:
        return _USAGE, keep
    if not sources:
        if keep is not None:
            return ("W ostatnim kroku nie było nowego odczytu. Wcześniejsze fragmenty są nadal zapisane. "
                    "Napisz „Podsumuj wszystkie znalezione źródła”, aby zobaczyć ich numery."), keep
        return "Potrzebuję odpowiedzi z potwierdzonymi odczytami [S#]. Najpierw porównaj dwie strony.", None
    if item.pair:
        return _compare_pair(sources, item.pair), keep
    if item.index is None:
        return _review(sources), keep
    i = item.index
    if not 1 <= i <= len(sources):
        return "W ostatnim zestawieniu nie ma takiego źródła.", keep
    host, row, parts = sources[i - 1]
    if not parts:
        return "Brakuje oznaczeń cytatów w tym zapisie. Nie mogę sprawdzić go dosłownie.", keep
    hits = [n for n, (_, _, values) in enumerate(sources, 1)
            if any(contains(value, item.quote) for value in values)]
    if i in hits:
        lead = (f"Znalazłem ten cytat w zapisanym fragmencie [S{i}] z {host}.\n"
                + capture_time053.label(row) + "\n"
                "Zgodność tekstu nie potwierdza prawdziwości informacji.")
    else:
        lead = (f"Nie znalazłem tego cytatu w zapisanych fragmentach [S{i}]. "
                "Na stronie może być więcej treści.")
    others = [f"[S{n}]" for n in hits if n != i]
    if others:
        lead += "\nTen sam tekst znalazłem w " + ", ".join(others) + "."
    return lead + "\nSprawdziłem zapis bez ponownego pobierania stron.", keep
