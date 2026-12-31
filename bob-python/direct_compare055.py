"""Read two explicit public URLs for one topic, without any discovery query."""
import re
from natural_chat import fold
import public_web,research,research_more054,web_search
URL=r"https://[^\s<>\x22\x27]+"
def requested(text):
 m=re.fullmatch(rf"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:strony|źródła|zrodla)\s+({URL})\s+(?:i|oraz|z)\s+({URL})\s+(?:pod\s+kątem|pod\s+katem|w\s+sprawie|na\s+temat)\s+(.+)",text.strip())
 if not m:return None
 u,v,q=m.groups()
 try:
  if public_web.validate(u)==public_web.validate(v):raise ValueError("Dwa adresy")
  q=web_search.check_query(q.strip(" .!?"))
  return u,v,q
 except (ValueError,TypeError):return ("","","")
def run(u,v,q,progress=None,preview=None):
 import direct_proof068
 answer,a=direct_proof068.run(u,v,q,progress,preview)
 return answer,a["sources"],a["read_sources"]
def anchor(u,v,q,links,sources):
 return {**research_more054.anchor(q,links,sources),"research_direct":[u,v]}
