"""Local per-project code checkpoints: store only safe relative names and SHA-256."""
import hashlib,json,re
from pathlib import Path
from natural_chat import fold
from project_audit052 import read_bytes
from project_read import scrub
from personal_memory import sensitive
KEY="project_checkpoint062"
LIMIT=150000
BAD="Nie potwierdziłem punktu kontrolnego. Wymagam pełnego dostępnego spisu obsługiwanego kodu (maks. 100 plików, 80 kB na plik i 4 MiB łącznie), bez danych dostępowych. Poprzedni punkt bez zmian."
MISSING="Nie ma punktu kontrolnego tego projektu. Napisz „Zapisz punkt kontrolny kodu projektu”."
def request(t):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 if t in ("zapisz punkt kontrolny kodu projektu","zapisz stan kodu projektu"):return "save"
 if t in ("porownaj kod projektu z punktem kontrolnym","co zmienilo sie w kodzie projektu","sprawdz zmiany kodu od punktu kontrolnego"):return "compare"
 return None
def eligible(p):
 return isinstance(p,str) and Path(p).suffix.lower() in (".py",".gd",".java",".kt",".js",".ts",".cpp",".c",".h",".hpp",".cs")
def safe(p):
 return eligible(p) and bool(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_./-]{0,159}",p)) and all(x not in (".","..") and x and not x.startswith(".") for x in p.split("/")) and not sensitive(p) and scrub(p)==p
def snapshot(w):
 listing=w.list_inventory();paths=sorted(p for p in listing["files"] if eligible(p))
 if listing["truncated"] or len(paths)>100 or len(paths)!=len(set(paths)):raise ValueError(BAD)
 result={};total=0
 for p in paths:
  if not safe(p):raise ValueError(BAD)
  raw=read_bytes(w,p);total+=len(raw)
  if total>4*1024*1024 or scrub(raw.decode("utf-8-sig"))!=raw.decode("utf-8-sig") or b"\0" in raw:raise ValueError(BAD)
  result[p]=hashlib.sha256(raw).hexdigest()
 return result
def load(raw):
 if not isinstance(raw,str) or len(raw)>LIMIT:raise ValueError(BAD)
 def pairs(items):
  x=dict(items)
  if len(x)!=len(items):raise ValueError(BAD)
  return x
 d=json.loads(raw,object_pairs_hook=pairs)
 if type(d)!=dict or len(d)>4:raise ValueError(BAD)
 for k,v in d.items():
  if not re.fullmatch(r"[a-f0-9]{64}",k) or type(v)!=dict or len(v)>100:raise ValueError(BAD)
  for p,sha in v.items():
   if not safe(p) or not isinstance(sha,str) or not re.fullmatch(r"[a-f0-9]{64}",sha):raise ValueError(BAD)
 return d
def apply(raw,key,mode,now):
 try:
  d=load(raw);assert re.fullmatch(r"[a-f0-9]{64}",key)
  if mode=="save":
   if key not in d and len(d)>=4:return None,BAD
   if not now:return None,BAD
   d[key]=now
   return json.dumps(d,ensure_ascii=True,separators=(",",":")),f"Zapisano punkt kontrolny: {len(now)} plików kodu. Tylko względne nazwy i SHA-256, bez treści plików. To nie kopia zapasowa; poprzedni punkt tego projektu zastąpiony. Niczego nie zmieniłem w projekcie."
  if key not in d:return None,MISSING
  old=d[key];added=sorted(now.keys()-old.keys());removed=sorted(old.keys()-now.keys());changed=sorted(p for p in now.keys()&old.keys() if now[p]!=old[p])
  out=[f"Od punktu kontrolnego kodu: dodane {len(added)}, usunięte {len(removed)}, zmienione {len(changed)}, bez zmian {len(now)-len(added)-len(changed)}."]
  for title,paths in (("Dodane",added),("Usunięte",removed),("Zmienione",changed)):
   if paths:out.append(title+": "+", ".join(paths[:8])+(" (+ kolejne)" if len(paths)>8 else ""))
  out.append("Porównanie nazw i SHA-256, nie ocena jakości kodu. Zmiana nazwy może wyglądać jak usunięcie i dodanie. Punkt kontrolny pozostaje bez zmian.")
  return None,"\n".join(out)
 except (ValueError,TypeError,KeyError,RecursionError,AssertionError):return None,BAD
def handle(chat,mode):
 try:
  now=snapshot(chat.s.w);key=chat.project_key()
  with chat.db:
   row=chat.db.execute("SELECT CASE WHEN length(cast(value AS blob))<=? THEN value END FROM chat_options WHERE name=?",(LIMIT,KEY)).fetchone()
   raw=row[0] if row else "{}"
   replacement,answer=apply(raw,key,mode,now)
   if replacement is not None:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(KEY,replacement))
  return answer
 except (OSError,ValueError,UnicodeError,TypeError):return BAD
