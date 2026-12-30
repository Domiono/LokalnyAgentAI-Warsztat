"""Scoped local search of official public Sphinx inventories.
No query sent to the publisher, no scraping search challenges, no code execution.
Only document URIs from a verified same-origin inventory are candidates.
"""
import re,zlib,http.client,time,threading
from collections import OrderedDict
from email.utils import parsedate_to_datetime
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

# Only an explicitly cacheable successful static inventory, never page evidence,
# queries or credentials. Memory-only, exact version/root, cap 3 x 2 MiB.
_CACHE=OrderedDict()
_LOCK=threading.Lock()
def cache_ttl(headers,now=None):
 if now is None:now=time.time()
 if headers.get("Set-Cookie") is not None or headers.get("Vary") is not None:return 0
 if "no-cache" in headers.get("Pragma","").lower():return 0
 cc=headers.get("Cache-Control","")
 if len(cc)>1024 or '"' in cc:return 0
 directives=[x.strip().lower() for x in cc.split(",")]
 names={x.split("=",1)[0].strip() for x in directives}
 if names & {"private","no-cache","no-store"} or "public" not in directives:return 0
 maxages=[x.split("=",1)[1].strip() for x in directives if re.fullmatch(r"max-age\s*=\s*[0-9]{1,10}",x)]
 if len(maxages)!=1 or sum(x.split("=",1)[0].strip()=="max-age" for x in directives)!=1:return 0
 age=headers.get("Age","0")
 if not re.fullmatch(r"[0-9]{1,10}",age):return 0
 try:
  date=parsedate_to_datetime(headers.get("Date",""))
  if date is None or date.tzinfo is None:return 0
  apparent=max(0,int(now-date.timestamp()+0.999))
 except (ValueError,TypeError,OverflowError):return 0
 return max(0,min(600,int(maxages[0])-max(int(age),apparent)))
def cache_get(root,now=None):
 if now is None:now=time.monotonic()
 with _LOCK:
  entry=_CACHE.get(root)
  if entry is None:return None
  if entry[0]<=now:_CACHE.pop(root,None);return None
  _CACHE.move_to_end(root);return entry[1]
def cache_put(root,raw,ttl,now=None):
 if ttl<=0 or len(raw)>CAP:return
 # Do not retain corrupt or empty inventories.
 if not inventory(root,raw):return
 if now is None:now=time.monotonic()
 with _LOCK:
  _CACHE[root]=(now+ttl,raw);_CACHE.move_to_end(root)
  while len(_CACHE)>3:_CACHE.popitem(last=False)
def fetch(root):
 origin,_=public_web.validate(root);u=root+"objects.inv"
 public_web.check_cooldown(origin)
 cached=cache_get(root)
 if cached is not None:return root,cached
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
   import research_stop059
   raw=research_stop059.read(result,CAP+1)
   if len(raw)>CAP:raise ValueError("Indeks przekracza limit")
   final=u.rsplit("/",1)[0]+"/"
   if final==root:
    # Combine repeated cache-control directives and reject ambiguous age/date.
    meta={}
    for key in ("Cache-Control","Age","Date","Set-Cookie","Vary","Pragma"):
     values=result.headers.get_all(key) or []
     if values:meta[key]=",".join(values) if len(values)==1 or key not in ("Date","Age") else "invalid"
    ttl=cache_ttl(meta)
    if ttl:cache_put(root,raw,ttl)
   return final,raw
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
