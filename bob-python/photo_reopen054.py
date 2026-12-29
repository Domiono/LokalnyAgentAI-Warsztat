"""Reopen the latest locally stored generated photo without a new job or byte copy."""
import re,struct
from natural_chat import fold
from artifact_photo import MAX_PNG
URL=re.compile(r"https://github\.com/[A-Za-z0-9._-]{1,100}/[A-Za-z0-9._-]{1,100}/actions/runs/[1-9][0-9]{0,20}")
def requested(text):
 return bool(re.fullmatch(r"(?:pokaz|otworz|wyswietl) (?:mi )?(?:ostatni|ostatnie) (?:wygenerowany |wygenerowane |zapisany |zapisane )?(?:obraz|zdjecie)[.!?]*",fold(text)))
def valid(png,url):
 return isinstance(png,bytes) and 24<=len(png)<=MAX_PNG and png[:8]==b"\x89PNG\r\n\x1a\n" and png[12:16]==b"IHDR" and struct.unpack(">II",png[16:24])==(512,512) and isinstance(url,str) and URL.fullmatch(url) is not None
def latest(db):
 row=db.execute("""SELECT p.message_id,p.png,p.url FROM chat_messages m
  LEFT JOIN chat_media_refs r ON r.message_id=m.id
  JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id)
  WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
  AND p.png IS NOT NULL AND p.url IS NOT NULL AND p.archive IS NULL
  ORDER BY m.id DESC LIMIT 1""").fetchone()
 return row[0] if row and valid(row[1],row[2]) else None
