"""Reopen a verified local or GitHub model with its exact preview, without a new job."""
import hashlib
import json
import re
import zipfile

from natural_chat import fold
from photo_reopen054 import URL
from artifact_model import model_preview
MAX_ARCHIVE = 8 * 1024 * 1024


def requested(text):
    return bool(re.fullmatch(r"(?:pokaz|otworz|wyswietl) (?:mi )?(?:ostatni|ostatnie) (?:wygenerowany |zapisany )?model 3d[.!?]*", fold(text)))


def local_marker(archive):
    return json.dumps({"kind": "local_model", "sha256": hashlib.sha256(archive).hexdigest()},
                      separators=(",", ":"))


def _record(db):
    row = db.execute("""SELECT p.message_id,p.png,p.url,p.archive,a.detail FROM chat_messages m
      LEFT JOIN chat_media_refs r ON r.message_id=m.id
      JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id)
      LEFT JOIN chat_anchors a ON a.message_id=m.id
      WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
      AND p.png IS NOT NULL AND p.archive IS NOT NULL
      AND (p.url IS NOT NULL OR a.detail LIKE ?)
      ORDER BY m.id DESC LIMIT 1""", ('{"kind":"local_model",%',)).fetchone()
    if not row:
        return None
    mid, preview, url, archive, marker = row
    if not isinstance(archive, bytes) or len(archive) > MAX_ARCHIVE:
        return None
    if url is None:
        if marker != local_marker(archive):
            return None
    elif not isinstance(url, str) or not URL.fullmatch(url):
        return None
    try:
        if model_preview(archive) == preview:
            return mid, marker if url is None else None
    except (ValueError, OSError, TypeError, AttributeError, zipfile.BadZipFile, RuntimeError):
        return None
    return None


def latest(db):
    row = _record(db)
    return row[0] if row else None


def reopen(chat):
    row = _record(chat.db)
    if row is None:
        return chat.result("Nie ma zachowanego, potwierdzonego modelu 3D w bieżącej historii.")
    original, marker = row
    answer = "Oto ostatni zapisany model 3D i jego podgląd. Nie zlecam ponownie generowania."
    with chat.db:
        mid = chat.add("assistant", answer, media_ref=original, commit=False)
        # Keep the local verification marker as the original message ages out.
        if marker:
            chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)", (mid, marker))
    return {"answer": answer, "history": chat.history(), "proposals": chat.s.proposals()}
