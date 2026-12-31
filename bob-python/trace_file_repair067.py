"""Private matched Python FileNotFoundError: read-only local data literal repair."""
import ast,re,hashlib
from pathlib import PurePosixPath
from natural_chat import fold
from pasted_trace065 import parse
from trace_audit052 import locations
from division_trace059 import PY
from function_probe059 import safe
from python_local_import064 import check
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
from trace_name_repair066 import PREFIX,distance
import negative_lesson065 as negative
PATH=r"[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\.(?:json|txt|md|toml|yaml|yml)"
ERROR=re.compile(r"FileNotFoundError: \[Errno 2\] No such file or directory: '("+PATH+r")'")
LABEL="Napraw brakujący plik z wklejonego tracebacku (raport nie jest zapisywany)"
BAD="Nie potwierdziłem jednej bezpiecznej poprawki brakującej ścieżki. Wymagam zgodnego odczytu lokalnego pliku i jednego podobnego pliku w tym samym katalogu. Niczego nie zmieniłem."
STALE="Plik źródłowy, plik danych lub zakres projektu zmienił się podczas kontroli ścieżki. Wklej aktualny traceback."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
def request(text):
 if not isinstance(text,str) or len(text)>8000:return None
 rows=text.replace("\r\n","\n").split("\n")
 if len(rows)>1 and rows[1]==PY and fold(rows[0]).rstrip(" .!?:") in PREFIX and text.strip().splitlines()[-1].startswith("FileNotFoundError:"):return "\n".join(rows[1:])
 return None
def valid_path(p):
 return bool(re.fullmatch(PATH,p) and len(p)<=160 and not any(part.startswith(".") or any(x in part.lower() for x in ("secret","credential","password","token","private_key")) for part in p.split("/")))
def inspect(source,line,fragment,missing,new):
 tree=check(source);rows=source.splitlines(keepends=True)
 if not 1<=line<=len(rows) or not rows[line-1].isascii() or rows[line-1].strip()!=fragment or any(re.search(r"\bopen\b",r) for i,r in enumerate(rows,1) if i!=line):raise ValueError(BAD)
 if re.search(r"\b(?:chdir|fchdir|exec|eval|globals|locals|__import__)\s*\(|\bimport\s*\*",source):raise ValueError(BAD)
 calls=[x for x in ast.walk(tree) if isinstance(x,ast.Call) and isinstance(x.func,ast.Name) and x.func.id=="open" and x.lineno==line]
 if len(calls)!=1:raise ValueError(BAD)
 call=calls[0]
 if call.lineno!=call.end_lineno or not 1<=len(call.args)<=2 or not isinstance(call.args[0],ast.Constant) or call.args[0].value!=missing:raise ValueError(BAD)
 if len(call.args)==2 and (not isinstance(call.args[1],ast.Constant) or call.args[1].value not in ("r","rt","rb")):raise ValueError(BAD)
 for k in call.keywords:
  if k.arg!="encoding" or not isinstance(k.value,ast.Constant) or k.value.value not in ("utf-8","utf8"):raise ValueError(BAD)
 # Only simple direct read, with-open or .read() consumption, never passed to arbitrary call.
 row=rows[line-1];x=call.args[0];token=row[x.col_offset:x.end_col_offset]
 if token not in ("'"+missing+"'",'"'+missing+'"'):raise ValueError(BAD)
 if not re.fullmatch(r'\s*(?:(?:with\s+)|(?:return\s+)|(?:[A-Za-z_]\w*\s*=\s*))?open\s*\([^()]*\)(?:\.read\(\))?(?:\s+as\s+[A-Za-z_]\w*\s*:)?\s*(?:#.*)?',row.rstrip("\r\n")):raise ValueError(BAD)
 rows[line-1]=row[:x.col_offset]+token[0]+new+token[0]+row[x.end_col_offset:]
 changed="".join(rows);x.value=new
 if ast.dump(check(changed))!=ast.dump(tree):raise ValueError(BAD)
 return changed
def scan(chat,trace=None,marker=None):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
 if inv["truncated"]:raise ValueError(BAD)
 if marker is not None:
  path,line,missing=(marker[k] for k in ("path","line","missing"))
  if marker["project"]!=project or marker["inventory"]!=digest(str(inv)) or path not in paths:raise ValueError(STALE)
  b=read_bytes(w,path);fragment=b.decode("utf-8").splitlines()[line-1].strip()
  if hashlib.sha256(b).hexdigest()!=marker["source"]:raise ValueError(STALE)
 else:
  item,frames=parse(trace);err=ERROR.fullmatch(trace.strip("\n").splitlines()[-1]);ref,fragment=frames[-1]
  hits=locations(ref,inv["files"])
  if item.name!="FileNotFoundError" or not err or len(hits)!=1 or not safe(hits[0][0]):raise ValueError(BAD)
  path,line=hits[0];missing=err[1];b=read_bytes(w,path)
  marker={"project":project,"inventory":digest(str(inv)),"path":path,"line":line,"missing":missing,"source":hashlib.sha256(b).hexdigest()}
 if "/" in path or not valid_path(missing) or w.path(missing).exists():raise ValueError(BAD)
 old=PurePosixPath(missing)
 options=[p for p in paths if valid_path(p) and PurePosixPath(p).parent==old.parent and PurePosixPath(p).suffix==old.suffix and len(old.stem)>=4 and 1<=distance(old.stem,PurePosixPath(p).stem)<=2]
 if len(options)!=1:raise ValueError(BAD)
 target=options[0];data=read_bytes(w,target);h=hashlib.sha256(data).hexdigest()
 if "target" in marker and (marker["target"]!=target or marker["target_sha"]!=h):raise ValueError(STALE)
 marker.update(target=target,target_sha=h)
 new=inspect(b.decode("utf-8"),line,fragment,missing,target)
 if project!=chat.project_key() or inv!=w.list_inventory() or read_bytes(w,path)!=b or read_bytes(w,target)!=data or w.path(missing).exists():raise RuntimeError(STALE)
 answer=f"FileNotFoundError: zgodny ostatni wiersz {safe_label(path)}:{line}. Brak lokalnej ścieżki odczytu {safe_label(missing)}; jedyny podobny istniejący plik w tym samym katalogu i formacie to {safe_label(target)}. Przygotowałem zmianę jednego literału ścieżki odczytu. Nie pobierałem plików ani nie uruchomiłem projektu. Zatwierdź zapis."
 return answer,path,new,marker
def handle(chat,trace):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,path,new,marker=scan(chat,trace);old=read_bytes(w,path).decode("utf-8")
  if negative.blocked(chat,marker["project"],path,old,new):return negative.BLOCK
  k=w.propose(path,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,marker=marker)!=(answer,path,new,marker):raise RuntimeError(STALE)
  if negative.blocked(chat,marker["project"],path,old,new):w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=digest(old),trace_file067=marker)
  return answer
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return negative.UNAVAILABLE
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,KeyError,IndexError,TypeError,SyntaxError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return BAD
def verify(chat,row):
 m=row.get("trace_file067")
 if m is None:return
 try:r=scan(chat,marker=m)
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=m:raise ValueError(STALE)
 if negative.blocked(chat,m["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf-8"),r[2]):raise ValueError(negative.BLOCK)
