"""Scoped local search of official public Sphinx inventories.
No query sent to the publisher, no scraping search challenges, no code execution.
Only document URIs from a verified same-origin inventory are candidates.
"""
import codecs,io,re,zlib,http.client,time,threading
from collections import OrderedDict
from email.utils import parsedate_to_datetime
from urllib.parse import urljoin,urlsplit
import public_web,research_stop059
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
 _store(root,raw,ttl,now)
def _store(root,raw,ttl,now=None):
 research_stop059.check()
 if now is None:now=time.monotonic()
 with _LOCK:
  _CACHE[root]=(now+ttl,raw);_CACHE.move_to_end(root)
  while len(_CACHE)>3:_CACHE.popitem(last=False)
def fetch(root,*,parsed=False):
 origin,_=public_web.validate(root);u=root+"objects.inv"
 public_web.check_cooldown(origin)
 cached=cache_get(root)
 if cached is not None:return root,inventory(root,cached) if parsed else cached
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
   raw=public_web.read_body(result,CAP,time.monotonic()+12)
   final=u.rsplit("/",1)[0]+"/"
   ttl=0
   if final==root:
    # Combine repeated cache-control directives and reject ambiguous age/date.
    meta={}
    for key in ("Cache-Control","Age","Date","Set-Cookie","Vary","Pragma"):
     values=result.headers.get_all(key) or []
     if values:meta[key]=",".join(values) if len(values)==1 or key not in ("Date","Age") else "invalid"
    ttl=cache_ttl(meta)
   # A cacheable first request previously parsed the same index twice.
   rows=inventory(final,raw) if parsed or ttl else None
   if ttl and rows:_store(root,raw,ttl)
   return final,rows if parsed else raw
  finally:conn.close()
 raise ValueError("Zbyt wiele przekierowań")

def _header_end(raw):
    """Match the four bounded Sphinx v2 header lines on both platforms."""
    if not isinstance(raw, bytes) or len(raw) > CAP:
        raise ValueError("Nieprawidłowy indeks.")
    headers = []
    pos = 0
    for _ in range(4):
        end = raw.find(b"\n", pos, pos + 1001)
        if end < 0:
            raise ValueError("Nieprawidłowy nagłówek indeksu.")
        headers.append(raw[pos:end])
        pos = end + 1
    if headers[0].strip() != b"# Sphinx inventory version 2" or b"zlib" not in headers[3].lower():
        raise ValueError("Nieobsługiwany format indeksu.")
    return pos


def _lines(raw, pos):
    """Inflate in blocks. Keep at most one bounded unfinished line across blocks."""
    decoder = io.IncrementalNewlineDecoder(codecs.getincrementaldecoder("utf-8")("replace"), True)
    source = memoryview(raw)
    stream = zlib.decompressobj()
    separators = ("\n", "\v", "\f", "\x1c", "\x1d", "\x1e", "\x85", "\u2028", "\u2029")
    total = lines = 0
    pending = ""
    while not stream.eof:
        research_stop059.check()
        data = stream.unconsumed_tail
        if not data:
            data = source[pos:pos + 32768]
            pos += len(data)
        block = stream.decompress(data, 65536)
        if not data and not block and not stream.eof:
            raise ValueError("Niekompletny indeks.")
        total += len(block)
        if total > INFLATED:
            raise ValueError("Indeks po dekompresji przekracza limit.")
        # Still check the complete stream after the entry limit. A damaged
        # tail cannot become an apparently usable index or enter the cache.
        if lines >= 100000:
            continue
        text = decoder.decode(block, final=stream.eof)
        parts = text.splitlines()
        if not parts:
            continue
        if pending is None:
            parts[0] = None  # Discard the remainder of an oversized record.
        elif pending:
            parts[0] = pending + parts[0]
        pending = "" if text.endswith(separators) else parts.pop()
        if pending and len(pending) > 2000:
            pending = None
        for line in parts:
            lines += 1
            if line and len(line) <= 2000:
                yield line
            if lines >= 100000:
                break
    if stream.unused_data or pos < len(raw):
        raise ValueError("Nadmiarowe dane na końcu indeksu.")
    if pending and lines < 100000:
        yield pending


_ENTRY = re.compile(r"(.+?)\s+(\S+:\S+)\s+(-?\d+)\s+(\S+)\s+(.*)")


def inventory(root, raw):
    pos = _header_end(raw)
    origin, _ = public_web.validate(root)
    rows, seen, pages = [], set(), {}
    for i, line in enumerate(_lines(raw, pos)):
        if not i % 128:
            research_stop059.check()
        if "std:" not in line:
            continue
        m = _ENTRY.fullmatch(line)
        if not m or m.group(2) not in ("std:doc", "std:label"):
            continue
        name, kind, _, location, display = m.groups()
        if location.endswith("$"):
            location = location[:-1] + name
        # Labels in one manual often refer to many sections of the same
        # page. Reuse its validated URL only within this index and root.
        location = location.partition("#")[0]
        url = pages.get(location)
        if url is None:
            try:
                url = urljoin(root, location)
                host, path = public_web.validate(url)
            except (ValueError, TypeError):
                continue
            if host != origin or not url.startswith(root) or not path.endswith(".html"):
                continue
            if len(pages) >= 256:
                pages.clear()
            pages[location] = url
        key = (url, name)
        if key in seen:
            continue
        rows.append({"url": url, "name": name, "label": name if display == "-" else display, "kind": kind})
        seen.add(key)
    research_stop059.check()
    return rows


def select(rows,query,limit=2):
 terms=set(re.findall(r"[a-z0-9]+",public_web.fold(query)))-{"blender","godot","python","4","8","3","5","format","document","docs"}
 if terms & {"glb","gltf"}:terms.update(("model","export","import","scene"))
 weights={"gltf":7,"glb":7,"texture":4,"export":3,"import":3,"model":3,"scene":1}
 scores={}
 for i,row in enumerate(rows):
  if not i%128:research_stop059.check()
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
 selected=selected_roots(query)
 if not selected:raise ValueError("Brak obsługiwanej dokumentacji")
 groups=[];fail=[];reasons=[]
 for name,root in selected:
  research_stop059.check()
  try:
   if fetcher is None:
    _,rows=fetch(root,parsed=True)
   else:
    final,raw=fetcher(root)
    rows=inventory(final,raw)
   candidates=select(rows,query)
   del rows
   if candidates:groups.append((name,candidates))
   else:fail.append(name);reasons.append(name+": brak dopasowania")
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,zlib.error) as e:fail.append(name);reasons.append(name+": "+type(e).__name__)
 if not groups:raise ValueError("Nie znaleziono pasujących stron w dokumentacji ("+", ".join(reasons)+")")
 links=[]
 for i in range(2):
  for name,rows in groups:
   if i<len(rows):links.append({"url":rows[i]["url"],"label":rows[i]["label"],"snippet":""})
 return {"scope":"official_docs","provider":"Oficjalne indeksy dokumentacji: "+", ".join(n for n,_ in groups)+(("; niedostępne: "+", ".join(fail)) if fail else "")+" (nie cały internet)","links":links[:5]}
