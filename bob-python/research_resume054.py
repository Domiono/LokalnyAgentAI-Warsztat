"""Explicitly restore the latest research context within current history only."""
import json,re
from natural_chat import fold
from research_bundle054 import combine,saved_rows

def requested(text):
 return bool(re.fullmatch(r"(?:wroc do ostatniego (?:researchu|wyszukiwania)|wznow ostatni research|pokaz ostatni research)[.!?]*",fold(text)))

def latest(db):
 rows=db.execute("SELECT m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id WHERE m.role IN ('user','assistant') ORDER BY m.id DESC LIMIT 40").fetchall()
 for reset,detail in rows:
  if reset:break
  try:a=json.loads(detail) if detail else None
  except (ValueError,TypeError):continue
  if isinstance(a,dict) and a.get("kind")=="research":
   if not isinstance(a.get("research_query"),str) or not saved_rows(a.get("research_all",[]),a["research_query"]):return None,None
   text,kept=combine(a)
   if kept is None or not kept.get("read_sources"):return None,None
   return "Wróciłem do ostatniego zachowanego researchu.\n"+text,kept
 return None,None
