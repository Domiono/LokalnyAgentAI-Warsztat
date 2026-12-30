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
  public_web.validate(u);public_web.validate(v)
  if u==v:raise ValueError("Dwa adresy")
  q=web_search.check_query(q.strip(" .!?"))
  return u,v,q
 except (ValueError,TypeError):return ("","","")
def run(u,v,q,progress=None,preview=None):
 public_web.validate(u);public_web.validate(v)
 if u==v:raise ValueError("Dwa adresy")
 result={"query":q,"provider":"Dwa wskazane adresy (bez wyszukiwania)","links":[{"url":u,"label":"S1","snippet":""},{"url":v,"label":"S2","snippet":""}]}
 answer,links,sources=research.run(q,q,search=lambda _:result,progress=progress,preview=preview)
 intro="Porównuję wyłącznie dwa wskazane adresy; nie rozstrzygam zgodności bez pasujących odczytów."
 if len(links)<2:intro+=" Nie uzyskałem dwóch pasujących odczytów, więc porównanie jest niepełne."
 return intro+"\n"+answer,links,sources
def anchor(u,v,q,links,sources):
 return {**research_more054.anchor(q,links,sources),"research_direct":[u,v]}
