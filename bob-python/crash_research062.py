"""Bridge local log markers to fixed public research queries, never sending logs."""
import re
from natural_chat import fold
from crash_compare062 import RULES
import research,research_audit059,research_stop059,public_web
QUERIES=("out of memory application troubleshooting","native crash debugging SIGSEGV SIGABRT","graphics device lost VK_ERROR_DEVICE_LOST","application parser compilation error troubleshooting","application resource not found troubleshooting","Android application not responding ANR")
HOLD="Najpierw porównaj dwa logi w bieżącym projekcie. Nie wysyłam prywatnych danych ani nie zgaduję rodzaju awarii."
def request(text):
 return " ".join(fold(text).split()).rstrip(" .!?") in ("poszukaj w internecie rozwiazania bledow z ostatnich logow","znajdz rozwiazanie w internecie dla awarii z logow","sprawdz w internecie bledy z ostatnich logow")
def plan(a,project):
 if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("scope")!="crashcompare062" or a.get("project")!=project:return None
 ids=a.get("crash_categories062")
 if not isinstance(ids,list) or not ids or any(type(i)!=int or not 0<=i<len(RULES) for i in ids) or ids!=sorted(set(ids)):return None
 return ids
def quote(row,id):
 for body in research_audit059.passages(row):
  m=re.search(RULES[id][1],body,re.I)
  if not m:continue
  # Only contiguous body text; include the marker, bounded length.
  toks=list(re.finditer(r"\S+",body));indices=[j for j,t in enumerate(toks) if t.start()<=m.start()<t.end()]
  if not indices:continue
  start=max(0,indices[0]-5);v=" ".join(t.group() for t in toks[start:start+22])
  if len(v)>=20 and len(v)<=350 and re.search(RULES[id][1],v,re.I):return v
 return None
def run(ids,progress=None,preview=None):
 if not ids:return HOLD,None
 out=["Szukam publicznych informacji o maksymalnie dwóch rodzajach markerów z drugiego logu. Wysyłam tylko ogólne hasła techniczne, bez logów, nazw plików ani projektu."]
 links=[];rows=[]
 for id in ids[:2]:
  research_stop059.check()
  if progress:progress("Sprawdzam: "+RULES[id][0])
  q=QUERIES[id]
  def show(event):
   if preview:preview({**event,"text":event.get("text","").replace("źródło [S","odczyt [R")})
  _,urls,sources=research.run(q,q,progress=progress,preview=show)
  out.append("\n"+RULES[id][0]+":")
  found=False
  for url,row in zip(urls,sources):
   if not isinstance(row,dict) or row.get("url")!=url:continue
   try:public_web.validate(url)
   except (ValueError,TypeError):continue
   v=quote(row,id)
   if not v:continue
   if url in links:continue
   links.append(url);r={"kind":"web","url":url,"excerpts":[v],"citation_indexes":[0]}
   if "read_at_epoch_ms" in row:r["read_at_epoch_ms"]=row["read_at_epoch_ms"]
   rows.append(r);out.append(f"[S{len(links)}] {url}\n• „{v}”");found=True;break
  if not found:out.append("Nie znalazłem odczytanego fragmentu zawierającego marker.")
 if len(ids)>2:out.append(f"Pozostałe rodzaje markerów: {len(ids)-2}; tej rundy ich nie sprawdzałem.")
 out.append("To publiczne wskazówki do dalszej diagnozy, nie potwierdzona przyczyna ani gotowa naprawa.")
 return "\n".join(out),({"kind":"research","sources":links,"read_sources":rows,"research_bundle":True} if links else None)
