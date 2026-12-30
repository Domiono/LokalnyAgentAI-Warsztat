"""Report Git markers locally. Only the user's explicit side of one JSON conflict can be staged."""
import hashlib
import re

from agent import digest
from json_format052 import format_json
from natural_chat import fold
from project_audit052 import batched, read_bytes, safe_label

_MARK = re.compile(r"^(<{7}|\|{7}|={7}|>{7})(?:[ \t][^\r\n]*)?$")
_SUSPECT = re.compile(r"^[ \t]*(?:<{7}|\|{7}|={7}|>{7})")
_FILE = r"([a-zA-Z0-9_./-]{1,160}\.json)"
_NO_PROPOSAL = ("Nie przygotowałem poprawki. Potrzebuję jednego kompletnego konfliktu Git "
                "i poprawnego JSON po wyborze strony. Plik pozostał bez zmian.")


def request(text):
    if not isinstance(text, str) or len(text) > 250:
        return None
    t = fold(text.strip()).rstrip(" .!?")
    if re.fullmatch(r"(?:znajdz|sprawdz|pokaz) (?:nierozwiazane )?konflikty (?:git|scalania)(?: w projekcie)?", t):
        return "scan", None
    match = re.fullmatch(r"(?i)(?:sprawdź|sprawdz|porównaj|porownaj|pokaz|pokaż) (?:strony )?konflikt(?:u)?(?: git)? w (?:pliku )?"
                         + _FILE + r"[.!?]?", text.strip())
    if match:
        return "check", match[1]
    match = re.fullmatch(r"(?i)(?:rozwiąż|rozwiaz) konflikt(?: git)? w (?:pliku )?" + _FILE +
                         r"[,]? (?:zachowaj|wybierz) (górną|gorna|dolną|dolna)(?: (?:wersję|wersje|stronę|strone))?[.!?]?",
                         text.strip())
    if match:
        return ("top" if fold(match[2]) == "gorna" else "bottom"), match[1]
    return None


def analyze(text):
    if len(text.encode("utf-8")) > 80000 or "\0" in text:
        raise ValueError("limit")
    spans = []
    broken = False
    start = base = mid = None
    for i, raw in enumerate(text.split("\n")):
        line = raw.removesuffix("\r")
        if not _SUSPECT.match(line):
            continue
        # Markdown underline rules made of '=' are common outside a hunk.
        if start is None and line.startswith("======="):
            continue
        match = _MARK.fullmatch(line)
        if not match:
            broken = True
            continue
        token = match[1][0]
        if token == "<" and start is None:
            start = i
        elif token == "|" and start is not None and mid is None and base is None:
            base = i
        elif token == "=" and start is not None and mid is None and line == "=======":
            mid = i
        elif token == ">" and mid is not None:
            spans.append((start, base, mid, i))
            start = base = mid = None
        else:
            broken = True
    return spans, broken or start is not None


def candidates(source):
    spans, broken = analyze(source)
    if broken or len(spans) != 1 or "\r" in source.replace("\r\n", ""):
        raise ValueError("ambiguous marker sequence")
    start, base, mid, end = spans[0]
    lines = source.split("\n")
    prefix, suffix = lines[:start], lines[end+1:]
    parts = (lines[start+1:(base if base is not None else mid)], lines[mid+1:end])
    result = []
    for part in parts:
        value = "\n".join(prefix + part + suffix)
        value = value.removesuffix("\r")
        try:
            format_json(value, False)  # checks duplicate keys and depth; do not rewrite tokens
            # Avoid reinterpreting a marker outside the selected hunk.
            if any(_SUSPECT.match(row) for row in value.split("\n")):
                raise ValueError("marker left")
        except (ValueError, RecursionError):
            result.append(None)
        else:
            result.append(value)
    return start + 1, end + 1, result


def scan(workspace):
    rows, failed, limited = batched(workspace, "markers")
    checked = complete = malformed = 0
    details = []
    for path, data in rows:
        try:
            spans, bad = analyze(data.decode("utf-8-sig"))
        except (ValueError, UnicodeError):
            failed += 1
            continue
        checked += 1
        complete += len(spans)
        malformed += int(bad)
        if spans or bad:
            line = f"wiersz {spans[0][0]+1}, bloki {len(spans)}" if spans else ""
            if bad:
                line += (", " if line else "") + "niespójne znaczniki"
            details.append(f"• {safe_label(path)} — {line}")
    out = [f"Konflikty Git. Pełne bloki: {complete}. Pliki z niespójnymi znacznikami: {malformed}.",
           f"Sprawdziłem {checked} plików. Nieodczytane: {failed}."] + details[:8]
    if limited or failed or len(details) > 8:
        out.append("Wynik częściowy. Limit to 40 plików, 2 MB i 8 pozycji na liście.")
    out.append("Sprawdziłem tekstowe znaczniki. Nie zmieniłem plików ani indeksu Git.")
    return "\n".join(out)


def run(w, req):
    action, path = req
    if action == "scan":
        return scan(w)
    try:
        raw = read_bytes(w, path)
        source = raw.decode("utf-8")
        first, last, (top, bottom) = candidates(source)
        if action == "check":
            status = lambda x: "poprawny JSON" if x is not None else "błąd JSON"
            return (f"Konflikt w {path}, wiersze {first}–{last}. Górna wersja: {status(top)}. "
                    f"Dolna wersja: {status(bottom)}. Nie wybrałem strony ani nie zapisałem zmian.")
        if action not in ("top","bottom"):
            raise ValueError("unknown choice")
        next_text = top if action == "top" else bottom
        if next_text is None:
            raise ValueError("invalid candidate")
        if w.pending or w.groups:
            return "Najpierw zatwierdź lub odrzuć oczekującą zmianę. Nie zastąpiłem jej."
        result = w.propose(path, next_text, expected=digest(source.replace("\r\n","\n")))
        w.pending[result["proposal"]]["exact_old"] = hashlib.sha256(raw).hexdigest()
        side = "górną" if action=="top" else "dolną"
        return (f"Przygotowałem {side} wersję pliku {path}. Sprawdziłem składnię JSON "
                "i brak powtórzonych kluczy. Sprawdź różnice i zatwierdź zapis. Nie zmieniłem indeksu Git.")
    except (ValueError, OSError, UnicodeError, RecursionError):
        return _NO_PROPOSAL
