"""Explore bounded same-origin public links from the last read web page.
No external search, no forms, no domain widening or remote instruction following.
"""
import re,time,http.client
from urllib.parse import urlsplit,unquote
from natural_chat import fold
import public_web,page_evidence,research_stop059,web_search,site_research055
HOLD="Najpierw odczytaj publiczną stronę i podaj jawne hasło, np. „Przeszukaj tę witrynę: instrukcja montażu”. Nie wysyłam prywatnego kontekstu."
def request(text):
 if not isinstance(text,str) or len(text)>160:return None
 match=re.fullmatch(r"(?:przeszukaj|przejrzyj|zbadaj) (?:te|ta) (?:witryne|strone)(?: w sprawie| w poszukiwaniu| pod katem)?[: ]+(.+)",fold(text).rstrip(" .!?"))
 return match[1].strip() if match else None
def plan(a,q):
 if not isinstance(a,dict) or a.get("kind")!="web" or not isinstance(a.get("links"),list):return None
 try:
  origin=public_web.validate(a["url"]);q=web_search.check_query(q)
  if len(q)>120 or public_web.domains(q) or not re.fullmatch(r"[a-z0-9 .()+_-]+",q) or re.search(r"\b(?:moj\w*|twoj\w*|nasz\w*|dane|konto\w*|prywatn\w*|adres\w*|projekt\w*|hasl\w*)\b",q):return None
  keys=page_evidence.local_keys(q)
  if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return None
  return origin[0],keys
 except (ValueError,TypeError,KeyError):return None
def run(a,q,progress=None,preview=None,limit=5):
 p=plan(a,q)
 if p is None:return HOLD,None
 domain,keys=p;research_stop059.begin();deadline=time.monotonic()+55
 frontier=[];known={public_web.validate(a["url"])};actual=set(known);tries=0;rows=[]
 def enqueue(links,depth):
  if not isinstance(links,list):return
  for link in links[:8]:
   if not isinstance(link,dict) or not isinstance(link.get("label"),str):continue
   url=link.get("url")
   try:key=public_web.validate(url)
   except (ValueError,TypeError):continue
   if key in known or key[0]!=domain:continue
   known.add(key)
   text=link["label"][:100]+" "+unquote(urlsplit(url).path).replace("/"," ").replace("-"," ")
   score=page_evidence.matches([text], keys)
   frontier.append((len(score[0][0]) if score else 0,depth,url))
 enqueue(a["links"],1)
 while frontier and tries<limit and len(rows)<3 and time.monotonic()<deadline:
  research_stop059.check()
  frontier.sort(key=lambda t:(-t[0],t[1]))
  score,depth,url=frontier.pop(0);original=public_web.validate(url)
  if original in actual:continue
  actual.add(original);tries+=1
  if progress:progress(f"Otwieram podstronę {tries}/{limit}: {domain}")
  try:
   page=public_web.read_url(url);research_stop059.check();anchor=page_evidence.anchor(page)
   if public_web.validate(anchor["url"])[0]!=domain:continue
  except public_web.RateLimit:break
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):continue
  key=public_web.validate(anchor["url"])
  if key!=original and key in actual:continue
  actual.add(key);known.add(key)
  body=page.get("evidence") or page.get("paragraphs",[])
  body=[x for x in body if isinstance(x,str) and 30<=len(x)<=350 and x!=page.get("title") and x not in page.get("headings",[])]
  hits=[row for matched,_,row in page_evidence.matches(body,keys) if matched==keys][:2]
  if hits:
   saved={k:anchor[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in anchor}
   saved.update(excerpts=hits,citation_indexes=list(range(len(hits))));rows.append(saved)
  if preview:preview({"url":anchor["url"],"title":page.get("title","") or "Odczytana podstrona","text":("Potwierdzony tekst: "+hits[0]) if hits else "Brak tekstu zawierającego wszystkie hasła."})
  if depth<2:enqueue(page.get("links"),depth+1)
 research_stop059.check()
 out=[f"Sprawdziłem podstrony wyłącznie {domain}. Próby odczytu: {tries}/{limit}; zewnętrzna wyszukiwarka nie była użyta."]
 for i,row in enumerate(rows,1):
  out.append(f"[S{i}] {row['url']}\n"+"\n".join("• „"+v+"”" for v in row["excerpts"]))
 if not rows:return "\n".join(out+["Nie potwierdziłem pasującego tekstu. To nie oznacza braku informacji w całej witrynie."]),None
 links=[r["url"] for r in rows]
 out.append("To zapisane fragmenty z jednej witryny; brak niezależnego porównania.")
 return "\n".join(out),{"kind":"research","sources":links,"read_sources":rows,"research_site":domain,"site_explore065":True}
