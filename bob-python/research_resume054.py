"""Explicitly restore the latest research context within current history only."""
import json
import re
from natural_chat import fold
from research_bundle054 import combine, saved_rows


HINT = "\nJeśli chcesz sprawdzić wcześniejsze odczyty, napisz „Wróć do ostatnich potwierdzonych źródeł”."


def confirmed_only(text):
    return bool(re.fullmatch(
        r"(?:wroc do ostatnich potwierdzonych zrodel|pokaz ostatnie potwierdzone zrodla)[.!?]*",
        fold(text)))


def requested(text):
    return confirmed_only(text) or bool(re.fullmatch(
        r"(?:wroc do ostatniego (?:researchu|wyszukiwania)|wznow ostatni research|pokaz ostatni research)[.!?]*",
        fold(text)))


def _empty_attempt(anchor):
    # Only skip a failed first attempt with a complete empty capture. A missing
    # or corrupt record must never look like a request to change the topic.
    return (type(anchor.get("research_round")) is int and anchor["research_round"] == 1
            and all(anchor.get(k) == [] for k in
                    ("sources", "read_sources", "research_seen", "research_all")))


def latest(db, confirmed=False):
    rows = db.execute(
        "SELECT m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id "
        "WHERE m.role IN ('user','assistant') ORDER BY m.id DESC LIMIT 40").fetchall()
    skipped = False
    for reset, detail in rows:
        if reset:
            break
        try:
            a = json.loads(detail) if detail else None
        except (ValueError, TypeError):
            if confirmed:
                break
            continue
        if not isinstance(a, dict) or a.get("kind") != "research":
            continue
        if not isinstance(a.get("research_query"), str):
            break
        import research_checkpoint068
        if a.get(research_checkpoint068.KEY) is True:
            text,kept=research_checkpoint068.result(a)
            if kept:return "Przywróciłem ukończone odczyty przerwanego researchu, bez internetu.\n"+text,kept
            break
        if confirmed and _empty_attempt(a):
            skipped = True
            continue
        if not saved_rows(a.get("research_all", []), a["research_query"]):
            break
        text, kept = combine(a)
        if kept is None or not kept.get("read_sources"):
            break
        if skipped:
            label = ("Przywróciłem wcześniejsze źródła. Ostatnia próba nie dała odczytu. "
                     "Te fragmenty mogą dotyczyć innego pytania.")
        elif confirmed:
            label = "Przywróciłem ostatnie potwierdzone odczyty z historii rozmowy."
        else:
            label = "Wróciłem do ostatniego zachowanego researchu."
        return label + "\n" + text, kept
    return None, None
