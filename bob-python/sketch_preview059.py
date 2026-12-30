"""Preview the last verified local 3D recipe in this conversation, without starting Blender."""
import json
import re

from local_blender059 import current
from natural_chat import fold
from sketch_renderer059 import render


EMPTY = "Nie ma lokalnego szkicu 3D. Napisz np. „Wymodeluj lokalnie drewnianą ławkę”."
INVALID = "Nie potwierdziłem danych ostatniego szkicu 3D. Wczytaj ponownie sprawdzoną receptę."
DIRECTIONS = {"studio": "z ukosa", "front": "z przodu", "back": "z tyłu",
              "left": "z lewej", "right": "z prawej", "top": "z góry"}
_COMMAND = re.compile(
    r"(?:pokaz|wyswietl|podejrzyj|zwizualizuj) (?:mi )?(?:ostatni )?szkic 3d"
    r"(?: z (ukosa|przodu|tylu|lewej|prawej|gory)(?: strony)?)?[.!?]*")
_VIEW = {fold(description[2:]): view for view, description in DIRECTIONS.items()}


def request(text):
    match = _COMMAND.fullmatch(" ".join(fold(text).split()))
    if match:
        return _VIEW[match[1] or "ukosa"]
    return None


def recent(db):
    rows = db.execute("""
        SELECT a.detail FROM chat_anchors a JOIN chat_messages m ON m.id=a.message_id
         WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
         ORDER BY m.id DESC LIMIT 40""")
    for detail, in rows:
        try:
            anchor = json.loads(detail)
        except (ValueError, TypeError, RecursionError):
            continue
        if isinstance(anchor, dict) and anchor.get("kind") == "local_blender":
            yield anchor


def latest(db):
    return next(recent(db), None)


def preview(chat, view, prior=None):
    anchor = latest(chat.db)
    if anchor is None:
        return chat.result(EMPTY)
    draft = current(chat, anchor)
    if not draft:
        return chat.result(INVALID)
    image = render(draft["recipe"], view)
    answer = (f"Szkic 3D {DIRECTIONS[view]}. To przybliżony podgląd kształtu i materiałów "
              "bez uruchamiania Blendera.")
    # A sketch of an already delivered model must not trigger a second ZIP recovery.
    if draft.get("recover") and prior != anchor:
        anchor = {"kind": "sketch_3d"}
    return present(chat, answer, anchor, image)


def present(chat, answer, anchor, image):
    """Reuse the stored PNG when the same sketch is shown again."""
    with chat.db:
        duplicate = chat.db.execute("""
            SELECT message_id FROM chat_media
             WHERE url IS NULL AND archive IS NULL AND length(png)=? AND png=? LIMIT 1""",
            (len(image), image)).fetchone()
        message = chat.add("assistant", answer, None if duplicate else image,
                           media_ref=duplicate[0] if duplicate else None, commit=False)
        chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)", (message, json.dumps(anchor)))
    return {"answer": answer, "history": chat.history(), "proposals": chat.s.proposals()}
