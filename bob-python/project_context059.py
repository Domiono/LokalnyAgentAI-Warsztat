"""Follow a bounded read of the same local file, without replaying prior commands."""
import hashlib
import re

import project_read
from everyday059 import phrase

_SCOPE = "local_text059"
_LIMIT = 80000
_MISSING = "Najpierw odczytaj plik w bieżącym projekcie, np. „Pokaż wiersze 1–10 w pliku main.py”."
_CHANGED = "Plik zmienił się od ostatniego odczytu. Podaj ponownie jego nazwę i zakres."
_FAILED = "Nie udało się odczytać projektu. Sprawdź dostęp do pliku tekstowego UTF-8 do 80 kB."
_PREFIX = re.compile(
    r"(?i)^(?:(?:hej|cze[sś][cć]|witaj)[ ,]+)?(?:bob(?:ie)?[ ,]+)?(?:prosz[eę][ ,]+)?"
    r"(?:(?:czy )?(?:mo[zż]esz|m[oó]g[lł]by[sś]|mog[lł]aby[sś]) (?:mi )?)?"
)
_VERB = re.compile(
    r"(?i)^(?:poka[zż](?:a[cć])?|pokaza[cć]|odczytaj|odczyta[cć]|przeczytaj|przeczyta[cć]|wy[sś]wietl)"
    r" +(?:mi +)?(?=(?:wiersz|lini|plik ))"
)
_EXPLICIT = re.compile(
    r"(?i)poka[zż] +(?:wiersz(?:e|y)?|lini(?:[eę]|i|jk[eę]|jki)) +(?:od +)?"
    r"([0-9]{1,8})(?: *(?:–|-|do) *([0-9]{1,8}))? +(?:w|z) +plik[u] +(.+)"
)
_LINE = r"(?:wiersz(?:e|y|u)?|lini(?:e|i|jke|jki|jek|jce))"
_VERBS = r"(?:(?:pokaz|pokazac|odczytaj|odczytac|przeczytaj|wyswietl) (?:mi )?)?"
_RANGE = re.compile(r"(?:(?:co jest|co widzisz) w )?(?:" + _LINE + r" )?(?:od )?([0-9]{1,8})"
                    r"(?: *(?:–|-|do) *([0-9]{1,8}))?(?: (?:w tym|z tego) pliku)?")
_NEIGHBOUR = re.compile(r"(nastepne|nastepnych|kolejne|kolejnych|poprzednie|poprzednich|pierwsze|pierwszych|ostatnie|ostatnich)"
                        r"(?: ([0-9]{1,4}))?(?: (" + _LINE + r"))?(?: (?:w tym|z tego) pliku)?")
_EXPLAIN = ("wyjasnij ten fragment", "wyjasnij ten fragment kodu", "co robi ten kod",
            "co robi ta funkcja", "co robi ten fragment", "wytlumacz ten fragment")
_UNCLEAR = ("nie rozumiem", "nie rozumiem tego", "wyjasnij prosciej", "wyjasnij to prosciej",
            "wytlumacz prosciej", "wytlumacz to prosciej", "podaj przyklad", "pokaz przyklad")
_EXAMPLE = ("nie rozumiem tego kodu", "wyjasnij na przykladzie", "pokaz na przykladzie",
            "wytlumacz na przykladzie", "pokaz to na przykladzie")
_TOOL = ("jakiego narzedzia uzyles", "czym to zrobiles", "jak to sprawdziles",
         "jak to odczytales", "jakim narzedziem to zrobiles")
_WHICH = ("ktory to plik", "jaki to plik", "co to za plik", "z ktorego pliku to jest",
          "ktory plik czytales", "o jaki plik chodzi", "jaki zakres pokazales", "ktore wiersze pokazales")
_NEXT = {"nastepne", "nastepnych", "kolejne", "kolejnych"}


def _local(anchor):
    return isinstance(anchor, dict) and anchor.get("kind") == "project_read" and (
        anchor.get("scope") == _SCOPE or ("located_path" in anchor and "scope" not in anchor))


def request(text, anchor):
    if not isinstance(text, str) or not text or len(text) > 600 or "\n" in text or "\r" in text:
        return None
    # Strip only the request prefix. File spelling, accents and case must be preserved.
    raw = _PREFIX.sub("", text.strip(), count=1)
    if _VERB.match(raw):
        raw = _VERB.sub("pokaz ", raw, count=1).rstrip("?!")
        raw = raw.rstrip(".").strip()
        raw = raw.replace("„", '"').replace("”", '"').replace("“", '"')
        direct = _EXPLICIT.fullmatch(raw)
        if direct:
            path = direct[3].strip().strip('"\x27')
            return "range", path, int(direct[1]), int(direct[2] or direct[1])
        original = project_read.command(raw)
        if original and original[0] == "read":
            return "read", original[1], 1, 40
    t = phrase(text)
    local = _local(anchor)
    if t in ("pokaz znaleziony plik", "odczytaj znaleziony plik", "pokaz ten plik"):
        return "read", None, 1, 40
    if local and t in _EXPLAIN:
        return "explain", None, 0, 0
    if local and anchor.get("scope") == _SCOPE and (t in _UNCLEAR or t in _EXAMPLE):
        action = "hint" if t in _UNCLEAR and anchor.get("range_hint") is True else "example"
        return action, None, 0, 0
    if local and t in _TOOL:
        return "tool", None, 0, 0
    if t in _WHICH and (local or "plik" in t):
        return "which", None, 0, 0
    body = re.sub(r"^(?:a teraz |teraz |a )?" + _VERBS, "", t, count=1)
    match = _RANGE.fullmatch(body)
    if match and (re.search(_LINE, body) or (local and body.startswith("od ") and match[2])):
        return "range", None, int(match[1]), int(match[2] or match[1])
    match = _NEIGHBOUR.fullmatch(body)
    if match and (match[3] or (local and match[2])):
        if not local and match[1] in _NEXT:
            return None  # Leave existing GitHub continuation untouched.
        action = ("next" if match[1] in _NEXT else "previous" if match[1].startswith("poprzed")
                  else "first" if match[1].startswith("pierwsz") else "last")
        return action, None, int(match[2]) if match[2] else -1, 0
    return None


def _path_ok(path):
    if not isinstance(path, str) or project_read.display_units(path) > 400 or any(ord(c) < 32 or ord(c) == 127 for c in path):
        return False
    if not path or ":" in path or "\\" in path:
        return False
    return all(part and not part.startswith(".") for part in path.split("/"))


def _has_selection(a):
    if not isinstance(a, dict) or a.get("scope") != _SCOPE:
        return False
    if any(type(a.get(k)) is not int for k in ("first", "last", "width", "total")):
        return False
    return (1 <= a["first"] <= a["last"] <= a["total"] <= _LIMIT
            and 1 <= a["last"]-a["first"]+1 <= a["width"] <= 40
            and isinstance(a.get("revision"), str) and re.fullmatch(r"[a-f0-9]{64}", a["revision"]) is not None)


def _revision(project, path, raw):
    return hashlib.sha256((project+"\0"+path+"\0").encode("utf-8") + raw).hexdigest()


def _describe(a):
    return f'Ostatnio czytałem plik {a["path"]}, wiersze {a["first"]}–{a["last"]} z {a["total"]}.'


def _range_help(anchor, message="Podaj poprawny zakres do 40 wierszy."):
    # A bad number does not create a file selection or move the last page.
    # A later read must still verify the project and snapshot.
    if not _has_selection(anchor):
        return message, None
    hint = f' W ostatnim odczycie numery wierszy były od 1 do {anchor["total"]}. Napisz np. „Pokaż wiersz 1”.'
    return message + hint, {**anchor, "range_hint": True}


_EXPRESSION = re.compile(r"return +([A-Za-z_][A-Za-z0-9_]{0,40}) *([+*/-]) *([A-Za-z_][A-Za-z0-9_]{0,40})")
_DEFINITION = re.compile(r"(?:async +)?(?:def|func) +([A-Za-z_][A-Za-z0-9_]{0,40})\([^)]{0,120}\) *:.*")
_UNSUITABLE = re.compile(r"(?i)(?:^|_)(?:password|passwd|haslo|secret|token|key|credential|true|false|none|null|self)(?:_|$)")
_MATH = {"+": "sumę", "-": "różnicę", "*": "iloczyn", "/": "iloraz"}


def _example(line, expr):
    # Illustrate the operator with fixed positive numbers only. The expression
    # from the file is never evaluated and no project test is recorded.
    left, op, right = expr.groups()
    b = 6 if left == right else 3
    inputs = f"{left} = 6" if left == right else f"{left} = 6 i {right} = 3"
    symbol = {"*": "×", "/": "÷", "-": "−"}.get(op, op)
    result = {"+": 6+b, "-": 6-b, "*": 6*b, "/": 6//b}[op]
    return f"Wiersz {line}. Przyjmijmy {inputs}. Wtedy 6 {symbol} {b} = {result}."


def _explain(a, content, example=False):
    lines = re.split(r"\r\n|\n|\r", content)
    facts = [_describe(a)]
    if a["path"].lower().endswith((".py", ".gd")):
        for i in range(a["first"], a["last"]+1):
            raw = lines[i-1]
            if project_read.display_units(raw) > 180 or project_read.scrub(raw) != raw:
                continue
            line = raw.strip()
            func = _DEFINITION.fullmatch(line)
            expr = _EXPRESSION.fullmatch(line)
            if func and not example:
                facts.append(f"Wiersz {i} wygląda na definicję funkcji {func[1]}.")
            elif expr and not (_UNSUITABLE.search(expr[1]) or _UNSUITABLE.search(expr[3])):
                if example:
                    facts.append(_example(i, expr))
                else:
                    facts.append(f"Dla liczb wyrażenie z wiersza {i} oblicza {_MATH[expr[2]]} wartości {expr[1]} i {expr[3]}.")
            if len(facts) == 5:
                break
    if example and len(facts) == 1:
        facts.append("Nie widzę tu prostego działania na dwóch liczbach. Wskaż wiersz ze zwracanym wyrażeniem.")
    elif len(facts) == 1:
        facts.append("W tym fragmencie nie rozpoznałem prostej definicji funkcji ani zwracanego wyrażenia.")
    facts.append("Nie uruchamiałem kodu.")
    return "\n".join(facts)


def run(work, project, cmd, anchor):
    action, path, start, end = cmd
    prior = path is None
    if prior:
        if not _local(anchor) or anchor.get("project") != project:
            return _MISSING, None
        if anchor.get("scope") == _SCOPE:
            if not _has_selection(anchor):
                return _MISSING, None
            path = anchor.get("path")
        elif action in ("read", "range"):
            path = anchor.get("located_path")
        else:
            return _MISSING, None
    if not _path_ok(path):
        return _MISSING if prior else _FAILED, None
    if prior and anchor.get("range_hint") is True:
        anchor = {k: v for k, v in anchor.items() if k != "range_hint"}
    if action == "hint":
        return _range_help(anchor)
    if action in ("read", "range"):
        if not 1 <= start <= end or end-start >= 40:
            return _range_help(anchor if prior else None)
        width = end-start+1
    elif action in ("which", "tool"):
        if action == "which":
            return _describe(anchor), anchor
        return ("Użyłem lokalnego podglądu pliku. Znam ścieżkę i zakres odczytu. "
                "Przed kolejnym odczytem porównam wersję pliku. Nie zapisywałem zmian."), anchor
    else:
        width = anchor["width"] if start == -1 or action in ("explain", "example") else start
        if not 1 <= width <= 40:
            return _range_help(anchor)

    # Obtain exactly one bounded snapshot. Always use Workspace's own path policy.
    target = work.path(path)
    if not target.is_file():
        return _FAILED, None
    with target.open("rb") as f:
        raw = f.read(_LIMIT+1)
    if len(raw) > _LIMIT:
        return _FAILED, None
    digest = _revision(project, path, raw)
    if prior and anchor.get("scope") == _SCOPE and digest != anchor["revision"]:
        return _CHANGED, None
    text = raw.decode("utf-8")
    if prior and anchor.get("scope") == _SCOPE:
        lines = re.split(r"\r\n|\n|\r", text)
        if len(lines)-int(not lines[-1]) != anchor["total"]:
            return _MISSING, None
        if action in ("explain", "example"):
            return _explain(anchor, text, action == "example"), anchor
        if action == "next":
            start = anchor["last"]+1
            if start > anchor["total"]:
                return "To już koniec odczytanego pliku.", anchor
            end = min(start+width-1, anchor["total"])
        elif action == "previous":
            end = anchor["first"]-1
            if end < 1:
                return "To już początek odczytanego pliku.", anchor
            start = max(1, end-width+1)
        elif action == "first":
            start, end = 1, min(width, anchor["total"])
        elif action == "last":
            end = anchor["total"]
            start = max(1, end-width+1)
    answer, first, last, total = project_read.render(
        path, text, start, end, preview=action == "read", backwards=action in ("previous", "last"))
    if prior and anchor.get("scope") == _SCOPE and start > total > 0 and not first:
        return _range_help(anchor, "Nie ma takiego wiersza w tym pliku.")
    if not first:
        return answer, None
    return answer, {"kind": "project_read", "scope": _SCOPE, "project": project, "path": path,
                    "first": first, "last": last, "width": width, "total": total, "revision": digest}


def reply(chat, text, anchor):
    cmd = request(text, anchor)
    if not cmd:
        return None
    try:
        answer, detail = run(chat.s.w, chat.project_key(), cmd, anchor)
    except (OSError, ValueError, UnicodeError):
        answer, detail = _FAILED, None
    return chat.result(answer, anchor=detail or {"kind": "project_read"})
