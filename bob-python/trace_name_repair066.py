"""Private, source-matched Python NameError diagnosis and one reviewed typo repair."""
import ast,re,keyword,builtins,hashlib
from natural_chat import fold
from pasted_trace065 import parse
from trace_audit052 import locations
from division_trace059 import PY
from function_probe059 import safe
from python_local_import064 import check
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
import negative_lesson065 as negative
from branch_guard066 import NAME
LABEL="Napraw błąd z wklejonego tracebacku (raport nie jest zapisywany)"
BAD="Nie potwierdziłem jednej lokalnej poprawki NameError. Sprawdzam tylko zgodny ostatni wiersz i jednoznaczne, wcześniej przypisane nazwy w prostej funkcji. Niczego nie zmieniłem."
STALE="Projekt, plik lub zakres lokalnych nazw zmieniły się podczas kontroli. Wklej aktualny traceback ponownie."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
NAMEERR=re.compile(r"NameError: name '("+NAME+r")' is not defined(?:\. Did you mean: '"+NAME+r"'\?)?")
PREFIX={"napraw ten blad","popraw ten blad","pomoz mi naprawic ten blad","napraw blad z raportu"}
def request(text):
 if not isinstance(text,str) or len(text)>8000:return None
 rows=text.replace("\r\n","\n").split("\n")
 if len(rows)>1 and rows[1]==PY and fold(rows[0]).rstrip(" .!?:") in PREFIX and text.strip().splitlines()[-1].startswith("NameError:"):return "\n".join(rows[1:])
 return None
def distance(a,b):
 p=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  q=[i]
  for j,y in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
  p=q
 return p[-1]
def inspect(source,line,fn,missing,fragment):
 tree=check(source)
 if not isinstance(tree,ast.Module) or len(source.splitlines())>5000 or len(missing)<4 or missing in vars(builtins) or keyword.iskeyword(missing):raise ValueError(BAD)
 # Only one plain definition, no dynamic globals/unknown star imports, no redeclared failing name.
 fs=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==fn]
 if len(fs)!=1:raise ValueError(BAD)
 f=fs[0]
 if f.decorator_list or f.args.vararg or f.args.kwarg or f.args.kwonlyargs or f.args.defaults or f.args.posonlyargs or f.returns or any(a.annotation for a in f.args.args):raise ValueError(BAD)
 for node in ast.walk(tree):
  if isinstance(node,(ast.Global,ast.Nonlocal)) or isinstance(node,ast.alias) and (node.name=="*" or (node.asname or node.name.split(".")[0])==missing) or isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ("exec","eval","globals","locals","setattr","__import__") or isinstance(node,ast.Name) and isinstance(node.ctx,(ast.Store,ast.Del)) and node.id==missing:raise ValueError(BAD)
  if isinstance(node,(ast.FunctionDef,ast.ClassDef,ast.arg)) and (getattr(node,"name",getattr(node,"arg",None))==missing):raise ValueError(BAD)
 rows=source.splitlines(keepends=True)
 if not 1<=line<=len(rows) or rows[line-1].strip()!=fragment or not 1<=len(f.body)<=20:raise ValueError(BAD)
 bound={a.arg for a in f.args.args};hits=[];new_name=None
 if any(x in vars(builtins) or keyword.iskeyword(x) for x in bound):raise ValueError(BAD)
 if any(re.search(r"\b"+re.escape(missing)+r"\b",r) for i,r in enumerate(rows,1) if i!=line):raise ValueError(BAD)
 for i,n in enumerate(f.body):
  if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
   target=n.targets[0].id;expr=n.value
   if i==len(f.body)-1 or target in bound or target in vars(builtins):raise ValueError(BAD)
  elif isinstance(n,ast.Return) and i==len(f.body)-1 and n.value is not None:target=None;expr=n.value
  else:raise ValueError(BAD)
  if n.lineno!=n.end_lineno or n.lineno!=expr.lineno or "#" in rows[n.lineno-1]:raise ValueError(BAD)
  # No calls, attributes, comprehensions, side effects, nested scopes or conditional bindings.
  names=[]
  for x in ast.walk(expr):
   if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load):names.append(x)
   elif isinstance(x,(ast.Load,ast.BinOp,ast.Add,ast.Sub,ast.Mult,ast.Div,ast.UnaryOp,ast.USub)):pass
   elif isinstance(x,ast.Constant) and type(x.value) in (int,float):pass
   else:raise ValueError(BAD)
  for x in names:
   if x.id in bound:continue
   if x.id!=missing or n.lineno!=line:raise ValueError(BAD)
   options=[b for b in bound if 1<=distance(missing,b)<=2]
   if len(options)!=1:raise ValueError(BAD)
   hits.append(x);new_name=options[0]
  if target:bound.add(target)
 if len(hits)!=1 or new_name is None:raise ValueError(BAD)
 x=hits[0];row=rows[line-1]
 # AST columns are UTF-8 bytes; ensure the single edited line is ASCII.
 if not row.isascii() or row[x.col_offset:x.end_col_offset]!=missing:raise ValueError(BAD)
 rows[line-1]=row[:x.col_offset]+new_name+row[x.end_col_offset:]
 candidate="".join(rows)
 x.id=new_name
 if ast.dump(tree)!=ast.dump(check(candidate)):raise ValueError(BAD)
 return candidate,new_name
def scan(chat,trace=None,marker=None):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory()
 if inv["truncated"]:raise ValueError(BAD)
 if marker is not None:
  path,line,fn,missing,sha=(marker[k] for k in ("path","line","function","missing","sha"))
  if marker["project"]!=project or marker["inventory"]!=digest(str(inv)) or path not in inv["files"]:raise ValueError(STALE)
  b=read_bytes(w,path)
  if hashlib.sha256(b).hexdigest()!=sha:raise ValueError(STALE)
  rows=b.decode("utf-8").splitlines();fragment=rows[line-1].strip()
 else:
  item,frames=parse(trace)
  if item.name!="NameError":raise ValueError(BAD)
  err=NAMEERR.fullmatch(trace.strip("\n").split("\n")[-1])
  if not err:raise ValueError(BAD)
  ref,fragment=frames[-1]
  f=re.fullmatch(r'  File "[^"\r\n]{1,400}\.py", line [1-9][0-9]{0,6}, in ('+NAME+r')',ref)
  hits=locations(ref,inv["files"])
  if not f or len(hits)!=1 or not safe(hits[0][0]):raise ValueError(BAD)
  path,line=hits[0];fn=f[1];missing=err[1];b=read_bytes(w,path)
  sha=hashlib.sha256(b).hexdigest()
  marker={"project":project,"inventory":digest(str(inv)),"path":path,"line":line,"function":fn,"missing":missing,"sha":sha}
 source=b.decode("utf-8")
 candidate,replacement=inspect(source,line,fn,missing,fragment)
 if project!=chat.project_key() or inv!=w.list_inventory() or read_bytes(w,path)!=b:raise RuntimeError(STALE)
 answer=f"NameError: potwierdziłem zgodny ostatni wiersz {safe_label(path)}:{line}. Nazwa {missing} nie jest przypisana; jedyna podobna wcześniej zdefiniowana lokalna nazwa to {replacement}. Przygotowałem zmianę jednego identyfikatora. Sprawdziłem składnię i lokalne wiązania, nie uruchomiłem projektu ani nie potwierdziłem wyniku. Zatwierdź zapis."
 return answer,path,candidate,marker
def handle(chat,trace):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,path,new,marker=scan(chat,trace)
  old=read_bytes(w,path).decode("utf-8")
  if negative.blocked(chat,marker["project"],path,old,new):return negative.BLOCK
  k=w.propose(path,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,marker=marker)!=(answer,path,new,marker):raise RuntimeError(STALE)
  if negative.blocked(chat,marker["project"],path,old,new):
   w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=digest(old),trace_name066=marker)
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
 marker=row.get("trace_name066")
 if marker is None:return
 try:r=scan(chat,marker=marker)
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=marker:raise ValueError(STALE)
 if negative.blocked(chat,marker["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf-8"),r[2]):raise ValueError(negative.BLOCK)
