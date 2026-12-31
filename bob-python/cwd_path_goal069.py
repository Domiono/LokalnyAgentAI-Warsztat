"""Portable, bounded script-relative local reads; never execute project code."""
import ast,re,hashlib
from pathlib import PurePosixPath
from natural_chat import fold
from coding_goal_host068 import authority
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
from function_probe059 import safe
from trace_file_repair067 import valid_path
HOLD="Nie potwierdziłem jednego lokalnego odczytu zależnego od katalogu uruchomienia. Niczego nie zmieniłem."
STALE="Kod, plik danych lub zakres projektu zmienił się podczas kontroli ścieżki. Ponów diagnozę."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
PATH=r"[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\.(?:json|txt|md|toml|yaml|yml)"
OPEN=r"open\((['\"])("+PATH+r")\1,[ \t]*(['\"])(?:r|rt)\3,[ \t]*encoding=(['\"])utf-8\4\)"
def allowed(goal):
 return authority(re.sub(r"(?i)\bpo uruchomieniu\b","po starcie",goal),"diagnosis")
def request(goal):
 if not isinstance(goal,str) or len(goal)>300 or allowed(goal) is None:return False
 t=fold(goal)
 return bool(re.search(r"\b(?:python|program\w*|skrypt\w*|aplikacj\w*)\b",t) and re.search(r"\b(?:plik\w*|danych|konfiguracj\w*)\b",t) and re.search(r"\b(?:katalog\w*|folder\w*|cwd)\b",t) and re.search(r"\b(?:inneg\w*|innym|inny|zmian\w*|niezalezn\w*|dowoln\w*|roznych)\b",t) and re.search(r"\b(?:nie|gubi\w*|znik\w*|blad\w*|odczyt\w*|czyt\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def shape(body):
 if len(body)>12000 or "\r" in body.replace("\r\n","") or not body.isascii() or "\0" in body or "-----BEGIN " in body:return None
 lines=body.splitlines(keepends=True);rows=[(i,x.rstrip("\r\n")) for i,x in enumerate(lines) if x.strip() and not x.lstrip().startswith("#")]
 imported=False
 if rows and rows[0][1]=="from pathlib import Path":imported=True;rows=rows[1:]
 if not rows:return None
 # Complete bounded top-level assignment or zero-argument read function with context manager.
 m=None;line=rows[0][0];at=line
 if len(rows)==1:
  m=re.fullmatch(ID+r"[ \t]*=[ \t]*"+OPEN+r"\.read\(\)",rows[0][1])
  if not m or rows[0][1].split("=")[0].strip() in ("Path","open","__file__"):return None
  literal=m[2];quote=m[1];start=m.start(1);end=m.end(2)+1
 elif len(rows)==3:
  f=re.fullmatch(r"def ("+ID+r")\(\):",rows[0][1])
  m=re.fullmatch(r"    with "+OPEN+r" as ("+ID+r"):",rows[1][1])
  if not f or not m or f[1] in ("Path","open","__file__") or m[5] in ("Path","open","__file__") or rows[2][1]!="        return "+m[5]+".read()":return None
  line=rows[1][0];literal=m[2];quote=m[1];start=m.start(1);end=m.end(2)+1
 else:return None
 if not valid_path(literal):return None
 newlines=list(lines);newlines[line]=newlines[line][:start]+"Path(__file__).resolve().parent / "+quote+literal+quote+newlines[line][end:]
 if not imported:newlines.insert(at,"from pathlib import Path"+("\r\n" if lines[at].endswith("\r\n") else "\n"))
 new="".join(newlines)
 try:ast.parse(body);ast.parse(new)
 except SyntaxError:return None
 return literal,new,line+1
def select(sources,paths):
 if any(p=="pathlib.py" or p.endswith("/pathlib.py") or p=="pathlib/__init__.py" or p.endswith("/pathlib/__init__.py") for p in paths):return None
 found=[]
 for p,b in sorted(sources.items()):
  s=shape(b)
  if s is None:continue
  literal,new,line=s;target=(PurePosixPath(p).parent/PurePosixPath(literal)).as_posix()
  if not valid_path(target) or target not in paths:continue
  if len([q for q in paths if q==literal or q.endswith("/"+literal)])!=1:continue
  found.append((p,target,new,line))
 return found[0] if len(found)==1 else None
def facts(chat):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=sorted(inv["files"]);py=[p for p in paths if p.endswith(".py")]
 if inv["truncated"] or len(py)>60 or any(not safe(p) for p in py):raise ValueError(HOLD)
 sources={p:read_bytes(w,p).decode("utf-8") for p in py}
 if sum(len(x) for x in sources.values())>1_000_000:raise ValueError(HOLD)
 s=select(sources,paths)
 if s is None:return None
 p,target,new,line=s;data=read_bytes(w,target)
 if chat.project_key()!=project or inv!=w.list_inventory() or any(read_bytes(w,q).decode("utf-8")!=b for q,b in sources.items()) or read_bytes(w,target)!=data:raise RuntimeError(STALE)
 m={"project":project,"paths":digest(str(paths)),"sources":{q:digest(b) for q,b in sources.items()},"data":hashlib.sha256(data).hexdigest(),"path":p,"target":target,"new":digest(new)}
 return p,target,new,line,m
def scan(chat,goal):
 f=facts(chat)
 if f is None:return None
 p,target,new,line,m=f;m["goal"]=goal
 return f"W {safe_label(p)}:{line} odczyt zależy od katalogu uruchomienia. Potwierdziłem jedyny lokalny plik {safe_label(target)} obok skryptu lub w jego podkatalogu. Ścieżka oparta na położeniu skryptu uniezależnia odczyt od katalogu roboczego; nie zmienia trybu ani kodowania. Kontrola statyczna, nie uruchomiłem projektu.",p,new,m
def guard(chat,p,new,m):
 import negative_lesson065 as n
 if n.blocked(chat,m["project"],p,read_bytes(chat.s.w,p).decode("utf-8"),new):raise ValueError(n.BLOCK)
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan(chat,goal)
  if r is None:return HOLD
  answer,p,new,m=r
  if not allowed(goal):return answer+" Nie zapisałem pliku."
  guard(chat,p,new,m);old=read_bytes(w,p).decode("utf-8")
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  w.pending[k].update(cwd_path069=m,exact_old=digest(old));verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("cwd_path069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 guard(chat,r[1],r[2],m)
