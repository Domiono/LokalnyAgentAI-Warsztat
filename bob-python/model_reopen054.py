"""Reopen locally saved model archive and exact preview, without another job."""
import re,zipfile
from natural_chat import fold
from photo_reopen054 import URL
from artifact_model import model_preview
MAX_ARCHIVE=8*1024*1024
def requested(text):
 return bool(re.fullmatch(r"(?:pokaz|otworz|wyswietl) (?:mi )?(?:ostatni|ostatnie) (?:wygenerowany |zapisany )?model 3d[.!?]*",fold(text)))
def latest(db):
 row=db.execute("""SELECT p.message_id,p.png,p.url,p.archive FROM chat_messages m
  LEFT JOIN chat_media_refs r ON r.message_id=m.id
  JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id)
  WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
  AND p.png IS NOT NULL AND p.url IS NOT NULL AND p.archive IS NOT NULL
  ORDER BY m.id DESC LIMIT 1""").fetchone()
 if not row or not isinstance(row[2],str) or not URL.fullmatch(row[2]):return None
 try:return row[0] if model_preview(row[3])==row[1] else None
 except (ValueError,OSError,TypeError,AttributeError,zipfile.BadZipFile,RuntimeError):return None
