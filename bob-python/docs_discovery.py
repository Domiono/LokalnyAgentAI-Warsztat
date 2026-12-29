"""Scoped local search of official public Sphinx inventories.
No query sent to the publisher, no scraping search challenges, no code execution.
Only document URIs from a verified same-origin inventory are candidates.
"""
import re,zlib,http.client
from urllib.parse import urljoin,urlsplit,urldefrag
import public_web
CAP=2*1024*1024
INFLATED=12*1024*1024
ROOTS={
 "blender":("Blender","https://docs.blender.org/manual/en/latest/"),
 "godot":("Godot","https://docs.godotengine.org/en/stable/"),
 "python":("Python","https://docs.python.org/3/"),
}
def selected_roots(query):
 t=public_web.fold(query)
 roots=[]
 for key,(name,root) in ROOTS.items():
  m=re.search(r"\b"+key+r"\b(?:\s+(\d{1,2}\.\d{1,2}))?",t)
  if not m:continue
  if m.group(1):
   if key=="blender":root=f"https://docs.blender.org/manual/en/{m.group(1)}/"
   elif key=="godot":root=f"https://docs.godotengine.org/en/{m.group(1)}/"
   else:root=f"https://docs.python.org/{m.group(1)}/"
  roots.append((name,root))
 return roots[:3]

def fetch(root):
 origin,_=public_web.validate(root);u=root+"objects.inv"
 for i in range(3):
  host,path=public_web.validate(u)
  if host!=origin or not path.endswith("/objects.inv"):raise ValueError("Niedozwolony adres indeksu")
  public_web.check_cooldown(host)
  conn=public_web.PinnedHTTPS(host,public_web.pinned_ip(host),12)
  try:
   conn.request("GET",path,headers={"Accept":"application/octet-stream,*/*","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/official-docs-index"})
   result=conn.getresponse()
   if result.status in (301,302,307,308):
    loc=result.getheader("Location")
    if not loc:raise ValueError("Brak przekierowania")
    u=urljoin(u,loc);continue
   if result.status==429:public_web.record_rate_limit(host,result.getheader("Retry-After"))
   if result.status!=200:raise ValueError("HTTP "+str(result.status))
   if result.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("Nieobsługiwane kodowanie")
   raw=result.read(CAP+1)
   if len(raw)>CAP:raise ValueError("Indeks przekracza limit")
   return u.rsplit("/",1)[0]+"/",raw
  finally:conn.close()
 raise ValueError("Zbyt wiele przekierowań")

def inventory(root,raw):
 if not isinstance(raw,bytes) or len(raw)>CAP:raise ValueError("Nieprawidłowy indeks")
 head=raw.split(b"\n",4)
 if len(head)!=5 or head[0].strip()!=b"# Sphinx inventory version 2" or b"zlib" not in head[3].lower():raise ValueError("Nieobsługiwany format indeksu")
 z=zlib.decompressobj();buf=z.decompress(head[4],INFLATED+1)
 if len(buf)>INFLATED or z.unconsumed_tail or not z.eof:raise ValueError("Indeks po dekompresji przekracza limit lub jest niekompletny")
 origin,_=public_web.validate(root);rows=[];seen=set()
 for line in buf.decode("utf-8","replace").splitlines()[:100000]:
  if len(line)>2000:continue
  m=re.fullmatch(r"(.+?)\s+(\S+:\S+)\s+(-?\d+)\s+(\S+)\s+(.*)",line)
  if not m or m.group(2) not in ("std:doc","std:label"):continue
  name,kind,_,location,display=m.groups()
  if location.endswith("$"):location=location[:-1]+name
  url=urldefrag(urljoin(root,location))[0]
  try:host,path=public_web.validate(url)
  except (ValueError,TypeError):continue
  if host!=origin or not url.startswith(root) or not path.endswith(".html"):continue
  key=(url,name)
  if key in seen:continue
  rows.append({"url":url,"name":name,"label":name if display=="-" else display,"kind":kind})
  seen.add(key)
 return rows

def select(rows,query,limit=2):
 terms=set(re.findall(r"[a-z0-9]+",public_web.fold(query)))-{"blender","godot","python","4","8","3","5","format","document","docs"}
 if terms & {"glb","gltf"}:terms.update(("model","export","import","scene"))
 weights={"gltf":7,"glb":7,"texture":4,"export":3,"import":3,"model":3,"scene":1}
 scores={}
 for row in rows:
  words=set(re.findall(r"[a-z0-9]+",public_web.fold(row["name"]+" "+row["label"])))
  score=sum(weights.get(t,2) for t in terms if any(w==t or len(t)>=4 and w.startswith(t) for w in words))
  if score<3:continue
  path=urlsplit(row["url"]).path
  # For documentation questions, prefer tutorial/manual pages over API type listings.
  if "/classes/" in path or "/class_" in path:score-=5
  if row["kind"]=="std:doc":score+=2
  if score<=0:continue
  old=scores.get(row["url"])
  if old is None or old[0]<score:scores[row["url"]]=(score,row)
 return [r for s,r in sorted(scores.values(),key=lambda x:(-x[0],x[1]["url"]))[:limit]]

def search(query,fetcher=None):
 fetcher=fetcher or fetch
 selected=selected_roots(query)
 if not selected:raise ValueError("Brak obsługiwanej dokumentacji")
 groups=[];fail=[];reasons=[]
 for name,root in selected:
  try:
   final,raw=fetcher(root);candidates=select(inventory(final,raw),query)
   if candidates:groups.append((name,candidates))
   else:fail.append(name);reasons.append(name+": brak dopasowania")
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,zlib.error) as e:fail.append(name);reasons.append(name+": "+type(e).__name__)
 if not groups:raise ValueError("Nie znaleziono pasujących stron w dokumentacji ("+", ".join(reasons)+")")
 links=[]
 for i in range(2):
  for name,rows in groups:
   if i<len(rows):links.append({"url":rows[i]["url"],"label":rows[i]["label"],"snippet":""})
 return {"scope":"official_docs","provider":"Oficjalne indeksy dokumentacji: "+", ".join(n for n,_ in groups)+(("; niedostępne: "+", ".join(fail)) if fail else "")+" (nie cały internet)","links":links[:5]}
