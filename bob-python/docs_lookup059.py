"""Look up a named built-in exception on one page of the Python manual.

The address is constructed from a restricted Python version. No user text,
file name or traceback is sent, and failures never trigger a general search.
"""
from typing import NamedTuple
import http.client
import re

import page_evidence
import research_stop059
import public_web
from natural_chat import fold


_HINTS = {
    "AttributeError": "Sprawdź typ obiektu i pisownię atrybutu. Ustal, czy obiekt nie ma wartości None.",
    "FileNotFoundError": "Sprawdź katalog roboczy i ścieżkę do pliku. Zwróć uwagę na wielkość liter.",
    "ImportError": "Sprawdź nazwę importowanego obiektu i wersję biblioteki. Wyklucz import cykliczny.",
    "IndentationError": "Sprawdź poziom wcięcia w podanym wierszu i początek poprzedniego bloku.",
    "IndexError": "Porównaj indeks z długością sekwencji. Sprawdź też przypadek pustej listy.",
    "KeyError": "Sprawdź obecność i typ klucza. Użyj get() tylko wtedy, gdy brak wartości jest dozwolony.",
    "ModuleNotFoundError": "Porównaj interpreter uruchamiający program z tym, w którym zainstalowano pakiet.",
    "NameError": "Sprawdź pisownię nazwy oraz to, czy została zdefiniowana w bieżącym zakresie przed użyciem.",
    "PermissionError": "Sprawdź, czy aplikacja ma prawo do tej operacji w wybranym katalogu.",
    "RecursionError": "Sprawdź warunek zakończenia i to, czy kolejne wywołania przybliżają program do tego warunku.",
    "SyntaxError": "Sprawdź nawiasy, cudzysłowy i dwukropek także w wierszu poprzedzającym zgłoszenie.",
    "TypeError": "Porównaj typy i liczbę przekazanych argumentów z wymaganiami funkcji lub operatora.",
    "UnicodeDecodeError": "Ustal kodowanie danych wejściowych i użyj go przy odczycie pliku.",
    "ValueError": "Sprawdź format i zakres wartości przed przekazaniem jej do funkcji.",
    "ZeroDivisionError": "Sprawdź wartość dzielnika i określ, jak program ma obsłużyć zero.",
}
_NAMES = {name.lower(): name for name in _HINTS}
_VERSION = r"(?: (3(?:\.[0-9]{1,2})?))?"
_NAME = r"(?:(?:blad|wyjatek) )?([a-z]{5,32})"
_EXPLAIN = re.compile(
    r"(?:co oznacza|co to(?: jest)?|jak naprawic|jak rozwiazac|wyjasnij|wytlumacz)"
    r"(?: mi)? " + _NAME + r" w python(?:ie)?" + _VERSION)
_FIND = r"(?:sprawdz|znajdz|wyszukaj|poszukaj)(?: mi)? "
_DOCS = r"w dokumentacji python(?:a)?" + _VERSION
_BEFORE = re.compile(_FIND + _DOCS + " " + _NAME)
_AFTER = re.compile(_FIND + _NAME + " " + _DOCS)


class Request(NamedTuple):
    name: str
    version: str

    @property
    def query(self):
        return f"Python {self.version} {self.name}"


def request(text):
    if not isinstance(text, str) or len(text) > 160:
        return None
    t = " ".join(fold(text).split()).rstrip(" .!?").removeprefix("prosze ")
    match = _EXPLAIN.fullmatch(t) or _AFTER.fullmatch(t)
    if match:
        name, version = match.groups()
    else:
        match = _BEFORE.fullmatch(t)
        if not match:
            return None
        version, name = match.groups()
    if name in _NAMES:
        return Request(_NAMES[name], version or "3")
    return None


def _passage(rows, name):
    """Match the visible Sphinx signature and the immediately following text."""
    pattern = re.compile(r"exception\s+" + re.escape(name) + r"(?:\s*\([^)]{0,100}\))?\s*¶?")
    for i, row in enumerate(rows[:299]):
        if not isinstance(row, str) or len(row) > 180 or not pattern.fullmatch(row.strip()):
            continue
        if i + 1 >= len(rows):
            break
        body = rows[i + 1]
        if (isinstance(body, str) and 25 <= len(body) <= 350
                and len(body.split()) >= 5 and not body.startswith("exception ")):
            return row, body
    return None


def local(item, verified_line=None):
    if verified_line is None:
        context = "Nie analizowałem plików projektu."
    elif type(verified_line) is int and 1 <= verified_line <= 9_999_999:
        context = (f"Potwierdziłem zgodność wiersza {verified_line} z raportem. "
                   "Nie uruchamiałem projektu. Treść raportu i plików pozostała lokalnie.")
    else:
        raise ValueError("Niepoprawny numer wiersza.")
    return f"{item.query}\nWskazówka lokalna. {_HINTS[item.name]}\n{context}"


def run(item, progress=None, preview=None, reader=None, *, verified_line=None):
    if item.name not in _HINTS or not re.fullmatch(r"3(?:\.[0-9]{1,2})?", item.version):
        raise ValueError("Nieznany wyjątek lub wersja.")
    report = progress or (lambda _: None)
    root = f"https://docs.python.org/{item.version}/"
    url = root + "library/exceptions.html"
    hint = local(item, verified_line)
    research_stop059.begin()
    report("Sprawdzam opis wyjątku w docs.python.org…")
    research_stop059.check()
    try:
        page = (reader or public_web.read_url)(url)
        research_stop059.check()
        if page["url"] not in (url, root + "builtins/exceptions.html"):
            raise ValueError("Inna wersja lub dokument.")
        passage = _passage(page["evidence"], item.name)
        if not passage:
            raise ValueError("Brak pasującego opisu wyjątku.")
        source = page_evidence.anchor(page)
    except (ValueError, KeyError, TypeError, OSError, http.client.HTTPException) as unavailable:
        import research_resume054
        report("Nie potwierdziłem wpisu w dokumentacji.")
        return hint + f"\nNie udało mi się potwierdzić opisu w dokumentacji ({public_web.issue(unavailable)})." + research_resume054.HINT, [], []
    source["excerpts"] = list(passage)
    source["citation_indexes"] = [1]
    report("Odczytano: docs.python.org")
    if preview:
        preview({"url": page["url"], "title": item.query, "text": passage[1]})
    answer = f"{hint}\nFragment dokumentacji [S1] „{passage[1]}”\n[S1] {page['url']}"
    return answer, [page["url"]], [source]
