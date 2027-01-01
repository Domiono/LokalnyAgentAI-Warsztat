"""Answer a few explicit personal questions from the user's saved sentence.

Only the narrowly recognized requests are intercepted. For them, a missing,
unreadable or ambiguous note must not cause a model to guess a personal fact.
"""
import json
import re
from typing import NamedTuple
import unicodedata

from natural_chat import fold
from personal_memory import command, name_note, apply, MAX_NOTE, MAX_NOTES, STORAGE_ERROR, apply_stored, normalize, sensitive, stored

_PREFIX = re.compile(
    r"^(?:(?:hej|czesc|witaj|bob|bobie|prosze|a|wiec)[, ]+){0,5}"
    r"(?:(?:(?:czy )?(?:pamietasz|wiesz)|powiedz mi|przypomnij mi|przypomnisz mi)[, ]+)?"
)
_WORD = r"[a-z]{2,30}(?:-[a-z]{2,30})?"
_OWN = r"(?:moj|moja|moje|moi) "
_NAME = re.compile(r"(?:jak (?:sie nazywa|nazywa sie|ma na imie)|jakie imie ma) (" + _OWN + _WORD + ")")
_COLOR = re.compile(r"(?:jakiego koloru (?:jest|sa)|jaki kolor (?:ma|maja)|jaki (?:ma|maja) kolor) (" + _OWN + _WORD + ")")
_FAVORITE = re.compile(r"(?:jaki|jaka|jakie|kto|co) (?:jest|to) (" + _OWN + r"ulubion[yae] " + _WORD + ")")
_HABIT = re.compile(r"(?:jaki|jaka|jakie) (" + _WORD + ") (" + _WORD + ")")
_PERSON = {"moj": "Twój", "moja": "Twoja", "moje": "Twoje", "moi": "Twoi"}
_VERBS = {"pije": "Pijesz", "jem": "Jesz", "lubie": "Lubisz", "wole": "Wolisz", "wybieram": "Wybierasz"}
_COLOR_WORD = re.compile(
    r"(?:(?:jasno|ciemno)?(?:bial|czarn|szar|zielon|niebieski?|czerwon|zolt|pomaranczow|"
    r"fioletow|rozow|turkusow|granatow|brazow|bezow|srebrn|zlot|bordow|kremow)[yaei])"
)
_UNCERTAIN = frozenset((
    "nie ani i oraz albo lub ale zamiast chyba moze czasem czasami gdyby gdy jesli dawniej kiedys "
    "poprzednio juz raczej poprzedni byly moj moja moje mnie sobie mojego mojej "
    "twoj twoja twoje uzyj uruchom wykonaj wyslij zapisz zapomnij zapamietaj usun"
).split())
_CONFLICT = ("Mam różne zapisy pasujące do pytania. Napisz „Co pamiętasz?”, żeby je sprawdzić. "
             "Nie zmieniłem żadnego wpisu.")
_MISSING = "Nie widzę jednoznacznej odpowiedzi w zapisanych informacjach. Napisz „Co pamiętasz?”, żeby je sprawdzić."
_SOURCE = re.compile(
    r"(?:skad (?:to |o tym )?wiesz|skad (?:to )?pamietasz|pokaz (?:mi )?(?:te notatke|ten wpis|wpis z pamieci)|"
    r"na jakiej notatce sie oparles|ktora notatke wykorzystales)"
)
_NO_SOURCE = "Nie mogę wskazać jednej aktualnej notatki. Napisz „Co pamiętasz?”, żeby sprawdzić wpisy."
_NO_EDIT = ("Nie wiem, który wpis poprawić. Niczego nie zmieniłem. "
            "Podaj obie informacje w formie „Zamiast …, zapamiętaj, że …”.")
_REFERENCES = ("tego", "tej informacji", "tej notatki")


class Question(NamedTuple):
    kind: str
    subject: str
    verb: str = ""


def question(text):
    if not isinstance(text, str) or not text or len(text) > 160:
        return None
    t = _PREFIX.sub("", " ".join(fold(text).split()).rstrip(" .!?"), count=1)
    if sensitive(t):
        return None
    for kind, pattern in (("name", _NAME), ("color", _COLOR), ("favorite", _FAVORITE)):
        match = pattern.fullmatch(t)
        if match:
            return Question(kind, match[1])
    match = _HABIT.fullmatch(t)
    if match:
        a, b = match.groups()
        if (a in _VERBS) != (b in _VERBS):
            return Question("habit", b, a) if a in _VERBS else Question("habit", a, b)
    return None


def _source_question(text):
    q = question(text)
    if q is not None:
        return q
    own = command(text)
    return Question("self_name", "") if own and own[0] == "user_name" else None


def _match(q, raw):
    if q.kind == "self_name":
        name = name_note(raw)
        return "Masz na imię " + name + "." if name else None
    # Work in whole words to keep the original spelling, including accents.
    raw = unicodedata.normalize("NFC", raw.strip()).removesuffix(".")
    words = raw.split()
    if not 3 <= len(words) <= 8:
        return None
    tokens = [fold(w) for w in words]
    if any(not re.fullmatch(_WORD, w) and w not in ("w", "z") for w in tokens):
        return None
    if q.kind == "habit":
        if tokens[0] != q.verb or q.subject not in (tokens[1], tokens[-1]):
            return None
        if (_UNCERTAIN.intersection(tokens[1:]) or tokens.count(q.subject) != 1
                or tokens[-1] in ("bez", "z", "w", "ze", "na", "do")):
            return None
        return _VERBS[q.verb] + " " + " ".join(words[1:]) + "."
    subject = q.subject.split()
    n = len(subject)
    if tokens[:n] != subject or _UNCERTAIN.intersection(tokens[n:]):
        return None
    tail = tokens[n:]
    if q.kind == "name":
        if tail[:-1] not in (["ma", "na", "imie"], ["nazywa", "sie"]) or len(tail[-1]) < 2:
            return None
        words[n:-1] = ["ma", "na", "imię"] if tail[0] == "ma" else ["nazywa", "się"]
    elif q.kind == "color":
        if tail[:-1] not in (["ma", "kolor"], ["jest", "koloru"], ["jest"], ["sa"]):
            return None
        if not _COLOR_WORD.fullmatch(tail[-1]):
            return None
    elif q.kind == "favorite":
        if not 2 <= len(tail) <= 5 or tail[0] != "to" or len(tail[-1]) < 2:
            return None
    else:
        return None
    return _PERSON[subject[0]] + " " + " ".join(words[1:]) + "."


def _related(q, note):
    # Conservative veto only. A partial match is never used to invent an answer.
    words = re.findall(r"[a-z]+(?:-[a-z]+)?", fold(note))
    if q.kind == "habit":
        if q.verb not in words:
            return False
        if q.subject in words:
            return True
        # Polish negation can change the case, e.g. kawę -> kawy.
        return (len(q.subject) >= 4 and q.subject[-1] in "aeioy"
                and any(w[:-1] == q.subject[:-1] and w[-1] in "aeiouy" for w in words))
    if " " + q.subject + " " not in " " + " ".join(words) + " ":
        return False
    if q.kind == "name":
        return any(w.startswith(("imie", "imion", "nazyw")) for w in words)
    if q.kind == "color":
        return any(w.startswith("kolor") or _COLOR_WORD.fullmatch(w) for w in words)
    return True


def answer(notes, q):
    if not isinstance(q, Question):
        return None
    if not isinstance(notes, list) or len(notes) > MAX_NOTES:
        return STORAGE_ERROR
    if q.kind == "self_name":
        if any(not isinstance(note, str) or not 1 <= len(note) <= MAX_NOTE for note in notes):
            return STORAGE_ERROR
        return apply(notes, "user_name")[1]
    candidates = {}
    ambiguous = False
    for note in notes:
        if not isinstance(note, str) or not 1 <= len(note) <= MAX_NOTE:
            return STORAGE_ERROR
        if sensitive(note):
            continue
        result = _match(q, note)
        if result:
            key = fold(result.rsplit(" ", 1)[-1] if q.kind in ("name", "color") else result)
            candidates.setdefault(key, result)
        elif _related(q, note):
            ambiguous = True
    if len(candidates) > 1 or candidates and ambiguous:
        return _CONFLICT
    return next(iter(candidates.values()), _MISSING)


def source_request(text):
    if not isinstance(text, str) or not text or len(text) > 160:
        return False
    clean = _PREFIX.sub("", " ".join(fold(text).split()).rstrip(" .!?"), count=1)
    return bool(_SOURCE.fullmatch(clean))


def reference(action, note):
    return (action == "correct" and isinstance(note, tuple) and len(note) == 2
            and isinstance(note[0], str) and normalize(note[0]) in _REFERENCES)


def marked(anchor):
    return (isinstance(anchor, dict) and anchor.get("kind") == "local_chat_history"
            and anchor.get("personal_fact") is True)


def previous(db):
    # The current user question was appended before this call. Preserve
    # internal context boundaries, which the UI history intentionally hides.
    rows = db.execute("""
        SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m
        LEFT JOIN chat_anchors a ON a.message_id=m.id
        ORDER BY m.id DESC LIMIT 6 OFFSET 1
    """).fetchall()
    result = []
    for role, content, reset, detail in reversed(rows):
        try:
            anchor = json.loads(detail) if detail and len(detail) <= 256 else None
        except (ValueError, TypeError, RecursionError):
            anchor = None
        result.append(dict(role=role, content=content, context_reset=reset, anchor=anchor))
    return result


def _citation(note):
    clean = " ".join(unicodedata.normalize("NFC", note).split()).removesuffix(".")
    return f"Skorzystałem z Twojej notatki „{clean}”. Nie sprawdzałem tej informacji w internecie."


def _source(notes, history):
    """Revalidate a visible answer against one current note. Never infer a
    target from a model answer, a different topic or a partial quotation.
    """
    if not notes or not isinstance(history, list):
        return None
    citations = []
    for stop in range(len(history), max(1, len(history)-6), -2):
        user, reply = history[stop-2:stop]
        if (not isinstance(user, dict) or not isinstance(reply, dict) or user.get("role") != "user"
                or reply.get("role") != "assistant" or not marked(reply.get("anchor"))
                or user.get("context_reset") or reply.get("context_reset")):
            return None
        text, displayed = user.get("content"), reply.get("content")
        if source_request(text):
            citations.append(displayed)
            continue
        q = _source_question(text)
        if q is None or displayed != answer(notes, q):
            return None
        matches = [note for note in notes if not sensitive(note) and _match(q, note)]
        if (len(matches) != 1 or _match(q, matches[0]) != displayed
                or any(c != _citation(matches[0]) for c in citations)):
            return None
        return q, matches[0]
    return None


def source(raw, history):
    notes = stored(raw)
    if notes is None:
        return STORAGE_ERROR
    match = _source(notes, history)
    return _citation(match[1]) if match else _NO_SOURCE


def correct_stored(raw, history, replacement):
    """Only an explicit correction on the same personal subject may write."""
    notes = stored(raw)
    if notes is None:
        return None, STORAGE_ERROR, False
    match = _source(notes, history)
    if (not match or any(normalize(v) in _REFERENCES for v in notes)
            or not isinstance(replacement, str) or not 1 <= len(replacement) <= MAX_NOTE
            or sensitive(replacement) or not _match(match[0], replacement)):
        return None, _NO_EDIT, False
    return apply_stored(raw, "correct", (match[1], replacement))
