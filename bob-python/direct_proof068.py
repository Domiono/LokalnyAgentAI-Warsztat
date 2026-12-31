"""Two explicitly selected URL slots, actual read evidence, retry only failed slot."""
import re
import public_web,research,research_more054,research_audit059 as audit,research_synthesis068 as synthesis,research_stop059,page_evidence,research_numbers066,research_checks059,research_resume054
KEY="direct_slots068"
RETRY="Spróbuj ponownie brakującego źródła."
HOLD="Nie ma jednego brakującego odczytu z dwóch wskazanych adresów. Podaj dwa publiczne adresy ponownie albo wskaż inne źródło do porównania."
def requested(text):
 return isinstance(text,str) and bool(re.fullmatch(r"(?:(?:prosze|to) )?(?:(?:sprobuj|sprawdz|odczytaj) ponownie (?:brakujacego|brakujace) zrodlo|sprobuj ponownie brakujacego zrodla|sprawdz jeszcze brakujace zrodlo)[.!?]*",public_web.fold(text)))
def full(row,q):
 keys=page_evidence.local_keys(q);nums=research_numbers066.constraints(q)
 return bool(keys) and any(found==keys and research_numbers066.permits(v,nums) for found,_,v in page_evidence.matches(audit.passages(row),keys))
def read_slot(url,q,existing,progress,preview):
 target=public_web.validate(url)
 for i,row in enumerate(existing,1):
  if public_web.validate(row["url"])==target:return {"requested":url,"actual":row["url"],"state":"duplicate","source":i},None
 attempted=[];issues=[]
 def reader(u):
  try:page=public_web.read_url(u)
  except research_stop059.Cancelled:raise
  except Exception as e:issues.append(public_web.issue(e));raise
  attempted.append(page["url"])
  return page
 result={"query":q,"provider":"Dwa wskazane adresy (bez wyszukiwania)","links":[{"url":url,"label":"Wskazany adres","snippet":""}]}
 def observe(e):
  if preview:preview({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
 _,links,rows=research.run(q,q,search=lambda _:result,reader=reader,progress=progress,preview=observe,prefer_full=True)
 research_stop059.check()
 try:actual=attempted[-1] if attempted and public_web.validate(attempted[-1])[0].removeprefix("www.")==target[0].removeprefix("www.") else None
 except (ValueError,TypeError):actual=None
 if actual:
  for i,row in enumerate(existing,1):
   if public_web.validate(row["url"])==public_web.validate(actual):return {"requested":url,"actual":actual,"state":"duplicate","source":i},None
 if not links or not rows:
  slot={"requested":url,"actual":actual,"state":"no_match" if actual else "failed","source":0}
  if issues:slot["issue"]=issues[-1]
  return slot,None
 row=rows[0];return {"requested":url,"actual":row["url"],"state":"full" if full(row,q) else "partial","source":len(existing)+1},row
def report(a,retry=False):
 q=a["research_query"];slots=a[KEY];out=["Porównuję wyłącznie dwa wskazane adresy; nie rozstrzygam zgodności bez pasujących odczytów.","Dwa wskazane adresy (bez wyszukiwania)."]
 if retry:out.append("Ponowiłem tylko brakujący wskazany adres. Nie pobierałem wcześniej zachowanej strony.")
 if any(s["state"]!="full" for s in slots):out.append("Nie uzyskałem dwóch pełnych, różnych odczytów, więc porównanie jest niepełne.")
 for n,s in enumerate(slots,1):
  out.append(f"Adres {n}: {s['requested']}")
  state=s["state"];i=s["source"]
  if state=="failed":
   out.append("Nie potwierdziłem odczytu tego adresu.")
   if s.get("issue"):out.append("Nie odczytałem "+public_web.validate(s["requested"])[0].removeprefix("www.")+" ("+s["issue"]+").")
   continue
  if state=="no_match":out.append("Odczytano stronę, ale brak pasującego tekstu.");continue
  if state=="duplicate":out.append(f"Ten adres prowadzi do już odczytanej strony [S{i}]. Nie liczę go jako drugiego źródła.");continue
  row=a["read_sources"][i-1]
  out.append(f"[S{i}] {row['url']} — "+("pełne dopasowanie haseł" if state=="full" else "częściowy odczyt, nie rozstrzyga pytania"))
  out.extend("• „"+v+"”" for v in audit.quoted(row))
 data,quotes,assessment=synthesis.assess(a,q);a[synthesis.KEY]=data
 if len(quotes)==2 and all(s["state"]=="full" for s in slots):
  summary=research_checks059.summary([quotes[1],quotes[2]]).strip()
  if summary:out.append(summary)
 out.append(assessment)
 if not a["sources"]:out.append(research_resume054.HINT.strip())
 if any(s["state"] in ("failed","no_match") for s in slots) and len(a["read_sources"])==1:out.append("Możesz poprosić: „"+RETRY+"”")
 if a["sources"]:out.append("Źródła odczytane przez Boba:\n"+"\n".join(f"[S{i}] {u}" for i,u in enumerate(a["sources"],1)))
 return "\n".join(out),a
def run(u,v,q,progress=None,preview=None):
 if public_web.validate(u)==public_web.validate(v):raise ValueError("Dwa adresy")
 rows=[];slots=[]
 for url in (u,v):
  slot,row=read_slot(url,q,rows,progress,preview);slots.append(slot)
  if row:rows.append(row)
 a=research_more054.anchor(q,[r["url"] for r in rows],rows);a.update(research_direct=[u,v],**{KEY:slots})
 return report(a)
def missing(a):
 if not isinstance(a,dict) or a.get("kind")!="research" or not isinstance(a.get(KEY),list) or len(a[KEY])!=2 or len(a.get("read_sources",[]))!=1 or not audit._sources(a):return None
 slots=a[KEY];targets=a.get("research_direct");q=a.get("research_query")
 if not isinstance(targets,list) or len(targets)!=2 or not isinstance(q,str):return None
 try:
  if public_web.validate(targets[0])==public_web.validate(targets[1]):return None
  if any(not isinstance(s,dict) or s.get("requested")!=t for s,t in zip(slots,targets)):return None
  missing=[i for i,s in enumerate(slots) if s.get("state") in ("failed","no_match") and s.get("source")==0]
  if len(missing)!=1:return None
  i=missing[0];other=slots[1-i]
  row=a["read_sources"][0]
  if other.get("state") not in ("full","partial") or other.get("source")!=1 or other.get("actual")!=row["url"]:return None
  if public_web.validate(other["requested"])[0].removeprefix("www.")!=public_web.validate(row["url"])[0].removeprefix("www."):return None
  return i
 except (ValueError,TypeError,KeyError):return None
def retry(a,progress=None,preview=None):
 i=missing(a)
 if i is None:return HOLD,a
 rows=list(a["read_sources"]);slots=list(a[KEY]);q=a["research_query"]
 slot,row=read_slot(slots[i]["requested"],q,rows,progress,preview)
 slots[i]=slot
 if row:rows.append(row)
 kept=research_more054.anchor(q,[r["url"] for r in rows],rows);kept.update(research_direct=a["research_direct"],**{KEY:slots})
 return report(kept,retry=True)
