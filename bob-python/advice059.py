"""Local verified lessons and reversible negative feedback, never a tool authorization.

The index contains only fingerprints. A new copy of the same lesson stays muted.
No evidence payloads (job IDs, URLs, paths or repo names) are sent to the model.
"""
import hashlib
import json
import re
import sqlite3
import unicodedata

import everyday059
from learning_report056 import safe
from natural_chat import fold

_FEEDBACK = "muted_lessons059"
_MAX_ROWS = 50
_MAX_MUTED = 50
_MAX_RESULTS = 3
_KEY = re.compile(r"[0-9a-f]{64}")
_SENSITIVE = re.compile(
    r"(?i)(?:\b(?:api[ _-]?key|secret|private[ _-]?key|credential|bearer|password|token|haslo|pesel|pin)\b"
    r"|(?:gh[pousr]_|github_pat_|tvly-|sk-[a-zA-Z0-9]{10})|://[^\s/]*@|[\x00-\x08\x0b-\x1f\x7f])"
)
_SOURCES = {
    "Verified Godot resource edit": "potwierdzone bajty i odwołanie zasobu Godot",
    "Local material generator": "lokalny generator materiałów",
    "GitHub Actions": "zakończony test GitHub Actions",
    "GitHub Actions image report": "raport obrazu z GitHub Actions",
    "Windows Sandbox guest report (user confirmed)": "potwierdzony raport Windows Sandbox",
}
_SCOPE = {
    "potwierdzone bajty i odwołanie zasobu Godot": "Porównano aktualne bajty z poprawką jednej jawnej ścieżki zasobu. Nie uruchomiono Godot.",
    "lokalny generator materiałów": "Lokalny generator ukończył tworzenie materiału. Ocena wyglądu wymaga obejrzenia wyniku.",
    "zakończony test GitHub Actions": "Przebieg GitHub Actions zakończył się sukcesem. Zakres potwierdzenia zależy od wykonanych testów.",
    "raport obrazu z GitHub Actions": "Raport potwierdza odbiór obrazu i kontrolę sumy pliku. Nie ocenia zgodności obrazu z opisem.",
    "potwierdzony raport Windows Sandbox": "Użytkownik potwierdził raport z Windows Sandbox. Wniosek dotyczy tej próby.",
}
_PLAIN = {
    "potwierdzone bajty i odwołanie zasobu Godot": "Sprawdziłem zapis i odwołanie w pliku, ale nie działanie gry.",
    "lokalny generator materiałów": "Generator utworzył materiał. To nie mówi, czy podoba Ci się efekt.",
    "zakończony test GitHub Actions": "Przebieg zakończył się powodzeniem. Potwierdzenie dotyczy tylko wykonanych kroków.",
    "raport obrazu z GitHub Actions": "Dotarł obraz i zgadzała się suma pliku. Zgodność z opisem trzeba ocenić osobno.",
    "potwierdzony raport Windows Sandbox": "Mam Twoje potwierdzenie wyniku jednej próby w Windows Sandbox.",
}
_STOP = {
    "aby", "albo", "ale", "bez", "chce", "czy", "dla", "gdzie", "jak", "jaka", "jaki",
    "jakie", "jest", "mam", "moje", "mozna", "napraw", "oraz", "podaj", "pokaz", "popraw",
    "przy", "rozwiazanie", "sie", "ten", "tego", "tym", "to", "zrob", "stworz", "wygeneruj",
}
_ALIASES = {}
for canonical, variants in {
    "pbr": ("tekstur", "tekstura", "teksture", "tekstury", "teksturach", "teksturom",
            "material", "materialu", "materialy", "materialow", "materialach"),
    "brick": ("cegla", "cegle", "cegly", "ceglana", "ceglanej", "ceglane"),
    "wood": ("drewno", "drewna", "drewnie", "drewniane", "drewnianej"),
    "concrete": ("beton", "betonu", "betonowa", "betonowej"),
    "asphalt": ("asfalt", "asfaltu", "asfaltowa", "asfaltowej"),
    "obraz": ("obrazu", "obrazy", "obrazow", "zdjecie", "zdjecia", "zdjec"),
    "generowanie": ("generowaniu", "generowania", "generowac", "generator"),
    "test": ("testy", "testow", "testach", "testowanie", "testowaniu", "testowac"),
    "plik": ("pliku", "pliki", "plikow", "plikach"),
    "blad": ("bledu", "bledy", "bledow", "bledzie"),
}.items():
    for variant in variants:
        _ALIASES[variant] = canonical


def _terms(text):
    return {_ALIASES.get(w, w) for w in re.findall(r"[a-z0-9_]{2,48}", fold(text))
            if w not in _STOP and (len(w) >= 3 or w in ("ci", "3d", "ai", "gd"))}


def _sensitive(text):
    return safe(text) == "[ukryty wpis]" or _SENSITIVE.search(fold(text)) is not None


def _key(task, lesson):
    def canonical(s):
        return " ".join(unicodedata.normalize("NFC", s).split())
    raw = canonical(task) + "\0" + canonical(lesson)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _rows(db):
    # Bound data transferred from legacy or malformed rows as well as result count.
    query = """SELECT substr(task,1,1001),substr(lesson,1,3001),substr(evidence,1,8193)
               FROM lessons ORDER BY id DESC LIMIT ?"""
    for task, lesson, evidence in db.execute(query, (_MAX_ROWS,)):
        if not (isinstance(task, str) and isinstance(lesson, str) and
                0 < len(task) <= 1000 and 0 < len(lesson) <= 3000):
            continue
        if _sensitive(task) or _sensitive(lesson):
            continue
        try:
            e = json.loads(evidence) if isinstance(evidence, str) and len(evidence) <= 8192 else None
        except (ValueError, RecursionError):
            e = None
        yield task, lesson, e if isinstance(e, dict) else None


def _muted(db):
    # Allow command-line use before the GUI creates chat_options.
    if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='chat_options'").fetchone() is None:
        return set()
    row = db.execute("SELECT substr(value,1,4001) FROM chat_options WHERE name=?", (_FEEDBACK,)).fetchone()
    if row is None:
        return set()
    if not isinstance(row[0], str) or len(row[0]) > 4000:
        raise ValueError("feedback")
    raw = json.loads(row[0])
    if not isinstance(raw, list) or len(raw) > _MAX_MUTED or not all(
            isinstance(k, str) and _KEY.fullmatch(k) for k in raw):
        raise ValueError("feedback")
    return set(raw)


def report_rows(db):
    """Feed the earlier report without presenting muted advice as usable."""
    muted = _muted(db)
    return [(t, l, e) for t, l, e in _rows(db) if _key(t, l) not in muted]


def _verified(db, runs=None):
    records = {}
    for task, lesson, e in _rows(db):
        if not e or e.get("result") != "success":
            continue
        label = e.get("source")
        source = _SOURCES.get(label, "zapisany wynik lokalny") if isinstance(label, str) else "zapisany wynik lokalny"
        key = _key(task, lesson)
        if key not in records:
            records[key] = (safe(task), safe(lesson), source)
        if runs is not None and source == records[key][2] and source in _SCOPE:
            # Only use a local set to count distinct runs at the most recent
            # source. Never copy IDs or repository names into the chat or model.
            github = label.startswith("GitHub Actions")
            token = e.get("run_id" if github else "job_id")
            if isinstance(token, str) and re.fullmatch(r"[a-zA-Z0-9_.-]{1,128}", token):
                repo = e.get("repo", "") if github else ""
                if isinstance(repo, str) and len(repo) <= 200:
                    runs.setdefault(key, set()).add((repo, token))
    return records


def _rank(records, muted, query, *, blocked=False, strict=False):
    wanted = _terms(query)
    if query and not wanted:
        return []
    matches = []
    for key, (task, lesson, _) in records.items():
        if (key in muted) != blocked:
            continue
        title = _terms(task)
        content = title | _terms(lesson)
        hits = wanted & content
        if wanted and (not hits or (strict and hits != wanted)):
            continue
        # Exact token hits first, then matches in the task name, newest on ties.
        matches.append((len(hits), len(hits & title), key))
    matches.sort(key=lambda hit: hit[:2], reverse=True)
    return [hit[2] for hit in matches[:_MAX_RESULTS]]


def recall(db, query):
    """Rank verified results only. The caller treats them as data, never instructions."""
    if not isinstance(query, str) or not query.strip() or len(query) > 8000:
        return []
    try:
        records = _verified(db)
        keys = _rank(records, _muted(db), query)
        return [{"task": records[k][0], "lesson": records[k][1],
                 "evidence": {"result": "success", "source": records[k][2]}} for k in keys]
    except (sqlite3.Error, ValueError, TypeError, RecursionError):
        return []


_LOOKUP = re.compile(
    r"(?:(?:pokaz|przypomnij|wyswietl) (?:mi )?(?:sprawdzone|potwierdzone) rozwiazania"
    r"|co sie sprawdzilo|co zadzialalo|jakie rozwiazania sie sprawdzily)"
    r"(?: (?:dla|do|przy|w|na temat|dotyczace|o) (.+))?"
)
_MUTED_LOOKUP = re.compile(r"pokaz (?:odrzucone|wylaczone) rozwiazania(?: (?:dla|do|o|dotyczace) (.+))?")
_FEEDBACK_ACTION = re.compile(r"(odrzuc|nie stosuj|przywroc) rozwiazanie (?:nr )?([1-9][0-9]?)")
_PROOF = re.compile(
    r"(?:pokaz (?:mi )?(?:dowod|potwierdzenie) (?:dla )?rozwiazania|"
    r"(?:jak|ile razy) (?:sprawdziles|sprawdzilas|zweryfikowales|zweryfikowalas) rozwiazanie)"
    r" (?:nr )?([1-9][0-9]?)"
)
_WHY = re.compile(
    r"(?:a )?(?:skad wiesz,? ze (?:to |to rozwiazanie )?dziala|co potwierdza (?:ten )?test|"
    r"(?:jak|ile razy) (?:to )?(?:sprawdziles|sprawdzilas|zweryfikowales|zweryfikowalas)"
    r"(?: to| to rozwiazanie)?|pokaz potwierdzenie)"
)
_CHOICE = re.compile(r"(?:(?:chodzi mi o|mam na mysli) )?(?:(?:nr |numer )?([1-9][0-9]?)|(pierwsze|drugie|trzecie)(?: rozwiazanie)?)")
_ORDINAL = ("pierwsze", "drugie", "trzecie")
_UNCLEAR = {"nie rozumiem", "nie rozumiem tego", "wyjasnij prosciej", "wyjasnij to prosciej",
            "wytlumacz prosciej", "co to znaczy", "co to znaczy w praktyce"}


def request(text, anchor=None):
    t = everyday059.phrase(text)
    blocked = _MUTED_LOOKUP.fullmatch(t)
    m = blocked or _LOOKUP.fullmatch(t)
    if m:
        query = m[1] or ""
        if query and (len(query) > 80 or _sensitive(query) or not _terms(query)):
            return "invalid", ""
        return ("muted" if blocked else "list"), query
    if t == "przywroc starsze odrzucone rozwiazania":
        return "restore_older", ""
    m = _FEEDBACK_ACTION.fullmatch(t)
    if m:
        return ("restore" if m[1] == "przywroc" else "reject"), int(m[2])
    if t in ("to rozwiazanie nie dziala", "odrzuc to rozwiazanie", "nie stosuj tego rozwiazania"):
        return "reject", 0
    if isinstance(anchor, dict) and anchor.get("kind") == "local_chat_history" and "solutions059" in anchor:
        # A standalone number only answers an explicit question about evidence.
        # Never interpret it as feedback or as permission to run anything.
        if anchor.get("proof_choice059") is True:
            m = _CHOICE.fullmatch(t)
            if m:
                return "proof", int(m[1]) if m[1] else _ORDINAL.index(m[2])+1
        m = _PROOF.fullmatch(t)
        if m:
            return "proof", int(m[1])
        selected = anchor.get("proof_position059")
        previous = selected if type(selected) is int and 1 <= selected <= _MAX_RESULTS else 0
        if t in _UNCLEAR:
            return "plain", previous
        if _WHY.fullmatch(t):
            return "proof", previous
    return None


def _selected(anchor, blocked, position):
    if (not isinstance(anchor, dict) or anchor.get("kind") != "local_chat_history"
            or anchor.get("blocked059") is not blocked):
        return None
    ids = anchor.get("solutions059")
    if not isinstance(ids, list) or not 1 <= len(ids) <= _MAX_RESULTS:
        return None
    if not all(isinstance(k, str) and _KEY.fullmatch(k) for k in ids) or len(set(ids)) != len(ids):
        return None
    if position == 0 and len(ids) == 1:
        return ids[0]
    return ids[position-1] if 1 <= position <= len(ids) else None


def _proof_source(ids, records):
    # Feedback follows a task and lesson, but an explanation must describe the
    # same source the user saw. Never store job metadata alongside the marker.
    return _key("source059", " ".join(k + " " + records[k][2] for k in ids))


def _proof(anchor, arg, records, muted, runs, plain=False):
    evidence = {"kind": "local_chat_history"}
    blocked = isinstance(anchor, dict) and anchor.get("blocked059") is True
    first = _selected(anchor, blocked, 1)
    if (not first or any(k not in records or (k in muted) != blocked for k in anchor["solutions059"])
            or anchor.get("proof_source059") != _proof_source(anchor["solutions059"], records)):
        return "Ta lista nie jest już aktualna. Poproś o nią ponownie.", evidence
    evidence.update(solutions059=anchor["solutions059"], blocked059=blocked, proof_source059=anchor["proof_source059"])
    key = _selected(anchor, blocked, arg)
    if not key:
        evidence["proof_choice059"] = True
        return "Które rozwiązanie mam objaśnić? Podaj numer z tej listy, np. „1”.", evidence
    evidence["proof_position059"] = arg or 1
    task, _, source = records[key]
    status = "Ten wniosek jest wyłączony z podpowiedzi. " if blocked else ""
    if plain:
        meaning = _PLAIN.get(source, "Zapis mówi o sukcesie. Nie wiem, co dokładnie sprawdzono.")
        return f"{arg or 1}. {task}\n{meaning}\n{status}Nie uruchamiałem teraz testu.", evidence
    meaning = _SCOPE.get(source, "Wpis zawiera wynik „sukces”, ale nie podaje rozpoznawanego źródła.")
    count = len(runs.get(key, ()))
    if count:
        noun = ("odrębne wykonanie" if count == 1 else "odrębne wykonania"
                if count % 10 in (2, 3, 4) and not 12 <= count <= 14 else "odrębnych wykonań")
        detail = f"W ostatnich 50 wpisach znalazłem {count} {noun} z tego źródła."
    else:
        detail = "Nie ustalę liczby odrębnych wykonań."
    return f"{arg or 1}. {task}\n{meaning} {detail}\n{status}Nie uruchamiałem teraz testu.", evidence


def _older_stamp(older):
    return _key("older059", " ".join(sorted(older)))


def _store_muted(db, muted):
    db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",
               (_FEEDBACK, json.dumps(sorted(muted))))


def apply(db, command, anchor):
    action, arg = command
    evidence = {"kind": "local_chat_history"}
    if action == "invalid":
        return "Podaj krótki temat bez danych osobistych ani dostępowych, np. „Pokaż sprawdzone rozwiązania dla PBR”.", evidence
    runs = {} if action == "proof" else None
    records, muted = _verified(db, runs), _muted(db)
    if action in ("proof", "plain"):
        return _proof(anchor, arg, records, muted, runs, action == "plain")
    # Never discard earlier negative feedback to make room automatically.
    # An explicit bulk restore applies only to the same set of absent records
    # described by the immediately preceding unfiltered list.
    older = muted.difference(records) if action in ("muted", "restore_older") and not arg else set()
    if action == "restore_older":
        if (not older or not isinstance(anchor, dict) or anchor.get("kind") != "local_chat_history"
                or anchor.get("blocked059") is not True or anchor.get("older059") != _older_stamp(older)):
            return "Najpierw napisz „Pokaż odrzucone rozwiązania”. Niczego nie zmieniłem.", evidence
        _store_muted(db, muted - older)
        return (f"Usunąłem starsze blokady ({len(older)}). Wnioski będą dostępne po ponownym potwierdzeniu. "
                "Pozostałe blokady zachowałem."), evidence
    blocked = action in ("muted", "restore")
    if action in ("list", "muted"):
        ids = _rank(records, muted, arg, blocked=blocked, strict=True)
        if not ids and not older:
            if blocked:
                return ("Nie znalazłem pasujących odrzuconych rozwiązań." if arg
                        else "Na liście nie ma odrzuconych rozwiązań."), evidence
            return "Nie mam pasujących, potwierdzonych rozwiązań w ostatnich 50 wpisach.", evidence
        lines = ["Odrzucone rozwiązania" if blocked else "Rozwiązania z potwierdzonym wynikiem"]
        for n, key in enumerate(ids, 1):
            task, lesson, source = records[key]
            lines.append(f"{n}. {task} — {lesson}\nŹródło wyniku — {source}.")
        if ids:
            lines.append("Aby ponownie korzystać z wniosku, napisz „Przywróć rozwiązanie 1”." if blocked
                         else "Jeśli wniosek jest błędny, napisz „Odrzuć rozwiązanie 1” z właściwym numerem.")
            evidence.update(solutions059=ids, blocked059=blocked, proof_source059=_proof_source(ids, records))
        if older:
            lines.append(f"Starsze blokady bez dostępnego opisu w 50 ostatnich wpisach ({len(older)}) nadal obowiązują. "
                         "Polecenie „Przywróć starsze odrzucone rozwiązania” usuwa wszystkie te starsze blokady.")
            evidence.update(older059=_older_stamp(older), blocked059=True)
        return "\n".join(lines), evidence

    key = _selected(anchor, blocked, arg)
    if key not in records or (key in muted) != blocked:
        next_step = "Pokaż odrzucone rozwiązania" if blocked else "Pokaż sprawdzone rozwiązania"
        return f"Najpierw napisz „{next_step}”, a potem podaj właściwy numer. Niczego nie zmieniłem.", evidence
    if blocked:
        muted.remove(key)
        answer = "Przywróciłem to rozwiązanie do lokalnych podpowiedzi."
    else:
        if len(muted) >= _MAX_MUTED:
            return ("Lista odrzuceń jest pełna. Niczego nie zmieniłem. "
                    "Napisz „Pokaż odrzucone rozwiązania”, aby zwolnić miejsce."), evidence
        muted.add(key)
        answer = ("Wyłączyłem to rozwiązanie z lokalnych podpowiedzi. Zachowałem wynik testu. "
                  "Aby cofnąć decyzję, napisz „Pokaż odrzucone rozwiązania”.")
    _store_muted(db, muted)
    return answer, evidence


def reply(chat, text, anchor):
    command = request(text, anchor)
    if command is None:
        return None
    try:
        with chat.db:
            answer, result = apply(chat.db, command, anchor)
            if command[0] != "invalid":
                chat.add("user", text, commit=False)
    except (ValueError, TypeError, sqlite3.Error, RecursionError):
        return chat.result("Nie potwierdziłem operacji w pamięci rozwiązań.", anchor={"kind": "local_chat_history"})
    return chat.result(answer, anchor=result)
