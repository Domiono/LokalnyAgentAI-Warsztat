"""One uniquely verified Boolean/comparison operator correction using typed CSV evidence."""
import re,hashlib
import typed_function_cases067 as probe
from project_audit052 import read_bytes
from program_adapters import safe_path
from example_memory059 import digest
import negative_lesson065 as negative
BAD="Nie potwierdziłem jednej poprawki warunku na podstawie testów. Wymagam 4–100 rozpoznanych prób, co najmniej jednej poprawnej i jednej błędnej, oraz dokładnie jednej zmiany operatora przechodzącej wszystkie próby. Bez zmian."
STALE="Funkcja, dane testowe lub zakres projektu zmieniły się podczas kontroli warunku. Ponów diagnozę."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
OPS={"and":("or",),"or":("and",),"==":("!=",),"!=":("==",),"<":("<=",">",">="),"<=":("<",">",">="),">":(">=","<","<="),">=":(">","<","<=")}
def request(t):
 m=re.fullmatch(r"(?iu)(?:napraw|popraw)\s+(?:warunki|warunek)\s+funkcji\s+w\s+pliku\s+("+probe.PATH+r")\s+z\s+testami\s+(?:z\s+pliku\s+)?([A-Za-z0-9_./-]{1,140}\.csv)[?!]?",t.strip())
 return m.groups() if m else None
def need(b):
 if not b:raise ValueError(BAD)
def candidates(path,source,csv):
 old=probe.results(path,source,csv);need(len(old)>=4 and "unknown" not in old and "pass" in old and "fail" in old)
 # At least four distinct independent typed inputs: repetitions cannot satisfy proof.
 f=probe.Function(path,source);rows=probe.cases(csv,f.params);need(len({tuple((type(v).__name__,v) for v in r[:-1]) for r in rows})>=4)
 return_rows=[m for m in re.finditer(r"(?m)^[ \t]+return[ \t]+([^\r\n]+)",source)]
 need(len(return_rows)==1);r=return_rows[0];body=r[1];operations=[]
 at=0
 while at<len(body):
  if not body[at:].strip():break
  m=probe.TOKEN.match(body,at);need(m);t=m[0].strip();pos=m.end()-len(t)
  if t in OPS:
   for op in OPS[t]:operations.append((r.start(1)+pos,r.start(1)+m.end(),t,op))
  at=m.end()
 need(0<len(operations)<=24);found=[]
 for a,b,old_op,new_op in operations:
  new=source[:a]+new_op+source[b:]
  try:results=probe.results(path,new,csv)
  except (ValueError,TypeError,SyntaxError,RecursionError):continue
  if all(v=="pass" for v in results):found.append((old_op,new_op,new))
 need(len(found)==1)
 return old.count("pass"),len(old),*found[0]
def scan(chat,text):
 path,csv=request(text) or (None,None);need(path is not None)
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();need(not inv["truncated"] and path in inv["files"])
 p=safe_path(w.root,csv,{".csv"})
 with p.open("rb") as f:raw=f.read(80001)
 need(len(raw)<=80000);data=raw.decode("utf-8-sig");src=read_bytes(w,path);source=src.decode("utf8")
 ok,total,before,after,new=candidates(path,source,data)
 with p.open("rb") as f:live=f.read(80001)
 need(project==chat.project_key() and inv==w.list_inventory() and src==read_bytes(w,path) and live==raw)
 answer=f"Potwierdziłem jedną poprawkę warunku {before} → {after}: wcześniej {ok}/{total} prób, po zmianie {total}/{total}. Wszystkie wcześniej zaliczone próby nadal przechodzą. Przygotowałem zmianę jednego operatora w {path}. To ograniczona ocena wyrażenia, nie uruchomienie projektu. Zatwierdź zapis."
 return answer,path,new,{"project":project,"task":text,"inventory":digest(str(inv)),"path":path,"new":digest(new),"source":digest(source),"csv":hashlib.sha256(raw).hexdigest()}
def handle(chat,text):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,path,new,marker=scan(chat,text);old=read_bytes(w,path).decode("utf8")
  if negative.blocked(chat,marker["project"],path,old,new):return negative.BLOCK
  k=w.propose(path,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,text)!=(answer,path,new,marker):raise RuntimeError(STALE)
  if negative.blocked(chat,marker["project"],path,old,new):w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=digest(old),typed_condition067=marker)
  return answer
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return negative.UNAVAILABLE
 except (ValueError,OSError,KeyError,TypeError,UnicodeError,RuntimeError,SyntaxError,RecursionError):
  if k:w.pending.pop(k,None)
  return BAD
def verify(chat,row):
 m=row.get("typed_condition067")
 if m is None:return
 try:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=m:raise ValueError(STALE)
 if negative.blocked(chat,m["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf8"),r[2]):raise ValueError(negative.BLOCK)
