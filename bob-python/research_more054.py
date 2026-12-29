"""One user-requested additional research pass without rereading known sources."""
import re
import web_search,public_web,research_bundle054
from natural_chat import fold
MAX_ROUNDS=3
def requested(text):
 return bool(re.fullmatch(r"(?:(?:prosze|to|teraz) )?(?:(?:poszukaj|szukaj|wyszukaj|znajdz|sprawdz) (?:innych|nowych|kolejnych|wiecej) zrodel|szukaj dalej|poszukaj dalej)[.!?]*",fold(text)))
def saved(anchor):
 if not isinstance(anchor,dict) or anchor.get("kind")!="research":return None
 try:q=web_search.check_query(anchor.get("research_query"))
 except ValueError:return None
 rounds=anchor.get("research_round",1)
 if type(rounds)!=int or not 1<=rounds<=MAX_ROUNDS:return None
 urls=[]
 for key in ("research_seen","sources"):
  rows=anchor.get(key)
  if not isinstance(rows,list):continue
  for u in rows[:12]:
   if not isinstance(u,str):continue
   try:public_web.validate(u)
   except (ValueError,TypeError):continue
   if u not in urls and len(urls)<12:urls.append(u)
 return q,rounds,urls
def anchor(q,links,sources,prior=(),rounds=1,all_rows=()):
 if not isinstance(all_rows,(list,tuple)):all_rows=[]
 return {"kind":"research","sources":links,"read_sources":sources,"research_query":q,"research_round":rounds,"research_seen":list(dict.fromkeys([*prior,*links]))[:12],"research_all":research_bundle054.saved_rows([*all_rows,*sources],q)}
