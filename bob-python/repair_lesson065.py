"""Private, reproducible arithmetic repair lessons. Never executes project code.

A lesson is recorded only from the last locally approved, byte-verified edit and
a uniquely reproduced repair that passes all saved examples. Store digests and
test count, not the code, source names, or conversational text.
"""
import json
import re
import sqlite3

import example_memory059 as mem
import example_repair059 as repair
import function_probe059 as probe
from agent import digest
from natural_chat import fold
from project_audit052 import read_bytes
from project_read import scrub

KEY = "repair_lessons065"
LIMIT = 32768
BAD = ("Nie potwierdziłem sprawdzonej naprawy. Potrzebuję ostatniej zapisanej poprawki "
       "wzoru i co najmniej trzech rozróżniających zapisanych prób.")
MISSING = "Nie mam sprawdzonej naprawy dla tego pliku i projektu."
STALE = "Zmieniono plik lub zapisane próby. To doświadczenie nie pasuje do aktualnych danych."
FIXED = "Plik nadal ma zapamiętaną, sprawdzoną wersję. Ponownie zaliczone próby: {0}/{0}."
SAVED = "Zapamiętałem sprawdzoną naprawę wzoru: była potwierdzona zapisem i ponownie zaliczyła {0}/{0} prób. Zapisuję jedynie odciski SHA-256 i liczbę prób. To nie jest trening wag."
RECURRENCE = "Wróciła dokładnie poprzednia wadliwa wersja. Odtworzyłem znaną poprawkę i ponownie zaliczyłem {0}/{0} prób."
DROP = "Usunąłem lokalne doświadczenie naprawy wzoru. Kod bez zmian."
CAPACITY = "Pamięć sprawdzonych napraw jest pełna (24 pliki). Usuń zbędne doświadczenie."


def request(text):
    if not isinstance(text, str) or len(text) > 400:
        return None
    t = " ".join(text.strip().rstrip(" .!?").split())
    if fold(t) in ("zapamietaj sprawdzona naprawe wzoru", "naucz sie tej naprawy wzoru",
                    "zapisz doswiadczenie z naprawy wzoru"):
        return "learn", None
    m = re.fullmatch(r"(?iu)(sprawdź|sprawdz|odtwórz|odtworz|usuń|usun) (?:sprawdzoną|sprawdzona|zapamiętaną|zapamietana) napraw[ęe] wzoru w (?:pliku )?(.{1,185})", t)
    if not m:
        return None
    if not probe.safe(m[2]):
        return "bad", None
    return {"sprawdz": "check", "odtworz": "replay", "usun": "drop"}[fold(m[1])], m[2]


def load(raw):
    def pairs(items):
        d = dict(items)
        if len(d) != len(items):
            raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw) > LIMIT:
        raise ValueError(BAD)
    data = json.loads(raw, object_pairs_hook=pairs)
    if type(data) is not dict or len(data) > 24:
        raise ValueError(BAD)
    for k, row in data.items():
        if (not mem.SHA.fullmatch(k) or type(row) is not list or len(row) != 4
                or any(type(s) is not str or not mem.SHA.fullmatch(s) for s in row[:3])
                or row[0] == row[1] or type(row[3]) is not int or not 3 <= row[3] <= 12):
            raise ValueError(BAD)
    return data


def encode(data):
    raw = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
    load(raw)
    return raw


def proof(raw, project, path):
    sig, rows, _ = mem.checked(raw)[mem.key(project, path)]
    # Deliberately exclude prior success flags, which are only observation history.
    return digest(json.dumps([sig, rows], separators=(",", ":"))), len(rows)


def clean(source):
    if type(source) is not str or not source or len(source.encode("utf-8")) > 80000 or "\0" in source or scrub(source) != source:
        raise ValueError(BAD)
    return source


def learned(raw, tests, project, path, before, after):
    """Pure proof: recomputes the allowed repair and verifies the exact saved edit."""
    data = load(raw)
    clean(before)
    clean(after)
    k = mem.key(project, path)
    h, count = proof(tests, project, path)
    _, replay = repair.plan(tests, project, path, before)
    if replay is None or replay != after:
        raise ValueError(BAD)
    row = [digest(before), digest(after), h, count]
    if data.get(k) == row:
        return None, "Ta sprawdzona naprawa jest już zapamiętana."
    if k not in data and len(data) >= 24:
        return None, CAPACITY
    data[k] = row
    return encode(data), SAVED.format(count)


def resolve(raw, tests, project, path, mode, current=None):
    """Pure check/replay/drop. A replay returns a candidate; never modifies files."""
    data = load(raw)
    k = mem.key(project, path)
    row = data.get(k)
    if row is None:
        return MISSING, None, None
    if mode == "drop":
        del data[k]
        return DROP, encode(data), None
    try:
        h, count = proof(tests, project, path)
        clean(current)
        if row[2:] != [h, count]:
            return STALE, None, None
        if digest(current) == row[1]:
            metrics = {}
            mem.apply(tests, project, "patch", path, None, current, metrics=metrics)
            if metrics.get("passed") != count or metrics.get("count") != count:
                return STALE, None, None
            return FIXED.format(count), None, None
        if digest(current) != row[0]:
            return STALE, None, None
        _, candidate = repair.plan(tests, project, path, current)
        if candidate is None or digest(candidate) != row[1]:
            return STALE, None, None
        label = RECURRENCE.format(count)
        if mode == "check":
            return label + f" Niczego nie zmieniłem. Możesz napisać „Odtwórz sprawdzoną naprawę wzoru w {path}”.", None, None
        if mode == "replay":
            return label + " Przejrzyj propozycję i zatwierdź zapis. Kod bez zmian do zatwierdzenia.", None, candidate
    except (ValueError, KeyError, TypeError, ArithmeticError, RecursionError):
        return STALE, None, None
    raise ValueError(BAD)


def stored(chat):
    row = chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?", (LIMIT+1, KEY)).fetchone()
    return row[0] if row else "{}"


def replace(chat, raw, updated):
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)", (KEY, "{}"))
        count = chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?", (updated, KEY, raw)).rowcount
        if count != 1:
            raise ValueError(STALE)


def handle(chat, cmd):
    import negative_lesson065
    mode, path = cmd
    w = chat.s.w
    if mode == "bad":
        return BAD
    if mode in ("learn", "replay") and (w.pending or w.groups):
        return repair.BUSY
    try:
        project = chat.project_key()
        raw, tests = stored(chat), repair.stored(chat)
        if mode == "learn":
            snapshot = chat.s.undo.candidate(w)
            _, path, before, after = snapshot
            updated, answer = learned(raw, tests, project, path, before.decode("utf-8"), after.decode("utf-8"))
            if snapshot != chat.s.undo.candidate(w):
                return STALE
            source = after.decode("utf-8")
            candidate = None
        else:
            source = read_bytes(w, path).decode("utf-8") if mode != "drop" else None
            answer, updated, candidate = resolve(raw, tests, project, path, mode, source)
        if (chat.project_key() != project or raw != stored(chat) or tests != repair.stored(chat)
                or source is not None and read_bytes(w, path).decode("utf-8") != source):
            return STALE
        if updated is not None:
            replace(chat, raw, updated)
        if candidate is not None:
            if negative_lesson065.blocked(chat,project,path,source,candidate):return negative_lesson065.BLOCK
            patch = w.propose(path, candidate, expected=digest(source.replace("\r\n", "\n")))["proposal"]
            w.pending[patch].update(exact_old=digest(source), example_project=project, repair_lesson065=True)
        return answer
    except negative_lesson065.Unavailable:return negative_lesson065.UNAVAILABLE
    except (OSError, ValueError, UnicodeError, KeyError, TypeError, ArithmeticError, sqlite3.Error, RecursionError):
        return BAD
