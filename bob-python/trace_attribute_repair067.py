"""Private AttributeError traceback: one missing local self-method typo."""
import ast,re,hashlib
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
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
ERROR=re.compile(r"AttributeError: '("+ID+r")' object has no attribute '("+ID+r")'(?:\. Did you mean:? '"+ID+r"'\?)?")
LABEL="Napraw błąd metody z wklejonego tracebacku (raport nie jest zapisywany)"
BAD="Nie potwierdziłem jednej lokalnej poprawki AttributeError. Potrzebuję zgodnego wywołania self i jednoznacznej własnej metody klasy bez dziedziczenia. Niczego nie zmieniłem."
STALE="Klasa, plik lub zakres projektu zmieniły się podczas kontroli metody. Wklej aktualny traceback."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
HOOKS={"__getattr__","__getattribute__","__setattr__","__new__","__init_subclass__","__class__"}
def request(text):
 if not isinstance(text,str) or len(text)>8000:return None
 rows=text.replace("\r\n","\n").split("\n")
 if len(rows)>1 and rows[1]==PY and fold(rows[0]).rstrip(" .!?:") in PREFIX and ERROR.fullmatch(text.strip().splitlines()[-1]):return "\n".join(rows[1:])
 return None
def simple(v):return isinstance(v,(ast.Name,ast.Constant)) and (not isinstance(v,ast.Constant) or type(v.value) in (str,int,float,bool,type(None)))
def signature(f):
 a=f.args
 if f.decorator_list or a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or f.returns or any(x.annotation for x in a.args) or any(not isinstance(x,ast.Constant) for x in a.defaults) or not a.args or len(a.defaults)>=len(a.args) or a.args[0].arg!="self":raise ValueError(BAD)
 return [x.arg for x in a.args[1:]],len(a.defaults)
def binds(params,defaults,call):
 if len(call.args)>len(params):return False
 used=set(params[:len(call.args)])
 for k in call.keywords:
  if k.arg not in params or k.arg in used:return False
  used.add(k.arg)
 return set(params[:len(params)-defaults])<=used
def inspect(source,line,klass,fn,missing,fragment):
 tree=check(source);rows=source.splitlines(keepends=True)
 if not 1<=line<=len(rows) or not rows[line-1].isascii() or rows[line-1].strip()!=fragment or len(missing)<4 or missing.startswith("_"):raise ValueError(BAD)
 classes=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==klass]
 if len(classes)!=1:raise ValueError(BAD)
 c=classes[0]
 if c.bases or c.keywords or c.decorator_list:raise ValueError(BAD)
 defs={}
 for n in c.body:
  if not isinstance(n,ast.FunctionDef) or n.name in defs or n.name==missing or n.name in HOOKS:raise ValueError(BAD)
  defs[n.name]=n
  signature(n)
 if fn not in defs:raise ValueError(BAD)
 # No dynamic self rebinding or attribute fabrication; regular self.x assignments
 # stay allowed except the missing name or candidate method name.
 for n in ast.walk(c):
  if isinstance(n,(ast.Global,ast.Nonlocal,ast.ClassDef)) and n is not c:raise ValueError(BAD)
  if isinstance(n,ast.Name) and n.id=="self" and isinstance(n.ctx,(ast.Store,ast.Del)):raise ValueError(BAD)
  if isinstance(n,ast.Call) and ((isinstance(n.func,ast.Name) and n.func.id in ("setattr","delattr","getattr","exec","eval","globals","locals","type")) or (isinstance(n.func,ast.Attribute) and n.func.attr in ("__setattr__","__delattr__","__getattribute__"))):raise ValueError(BAD)
  if isinstance(n,ast.Attribute) and n.attr in ("__dict__","__class__"):raise ValueError(BAD)
  if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name) and n.value.id=="self" and isinstance(n.ctx,(ast.Store,ast.Del)) and (n.attr==missing or n.attr in defs or n.attr in ("__dict__","__class__")):raise ValueError(BAD)
 caller=defs[fn];found=[]
 for n in caller.body:
  if n.lineno!=line:continue
  if isinstance(n,ast.Return):call=n.value
  elif isinstance(n,ast.Expr):call=n.value
  elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):call=n.value
  else:raise ValueError(BAD)
  if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Attribute) or not isinstance(call.func.value,ast.Name) or call.func.value.id!="self" or call.func.attr!=missing or call.lineno!=call.end_lineno:raise ValueError(BAD)
  found.append(call)
 if len(found)!=1:raise ValueError(BAD)
 call=found[0]
 if any(not simple(a) for a in call.args) or any(k.arg is None or not simple(k.value) for k in call.keywords):raise ValueError(BAD)
 options=[n for n,f in defs.items() if n!=fn and not n.startswith("_") and 1<=distance(n,missing)<=2 and binds(*signature(f),call)]
 if len(options)!=1:raise ValueError(BAD)
 replacement=options[0];row=rows[line-1];end=call.func.end_col_offset;start=end-len(missing)
 if row[start:end]!=missing:raise ValueError(BAD)
 rows[line-1]=row[:start]+replacement+row[end:];candidate="".join(rows);call.func.attr=replacement
 if ast.dump(check(candidate))!=ast.dump(tree):raise ValueError(BAD)
 return candidate,replacement
def scan(chat,trace=None,marker=None):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory()
 if inv["truncated"]:raise ValueError(BAD)
 if marker is not None:
  path,line,klass,fn,missing,sha=(marker[k] for k in ("path","line","class","function","missing","sha"))
  if marker["project"]!=project or marker["inventory"]!=digest(str(inv)) or path not in inv["files"]:raise ValueError(STALE)
  b=read_bytes(w,path)
  if hashlib.sha256(b).hexdigest()!=sha:raise ValueError(STALE)
  fragment=b.decode("utf-8").splitlines()[line-1].strip()
 else:
  item,frames=parse(trace);err=ERROR.fullmatch(trace.strip("\n").splitlines()[-1]);ref,fragment=frames[-1]
  f=re.fullmatch(r'  File "[^"\r\n]{1,400}\.py", line [1-9][0-9]{0,6}, in ('+ID+r')',ref)
  hits=locations(ref,inv["files"])
  if item.name!="AttributeError" or not err or not f or len(hits)!=1 or not safe(hits[0][0]):raise ValueError(BAD)
  path,line=hits[0];klass,missing=err.groups();fn=f[1];b=read_bytes(w,path);sha=hashlib.sha256(b).hexdigest()
  marker={"project":project,"inventory":digest(str(inv)),"path":path,"line":line,"class":klass,"function":fn,"missing":missing,"sha":sha}
 source=b.decode("utf-8");new,replacement=inspect(source,line,klass,fn,missing,fragment)
 if project!=chat.project_key() or inv!=w.list_inventory() or read_bytes(w,path)!=b:raise RuntimeError(STALE)
 answer=f"AttributeError: zgodny ostatni wiersz {safe_label(path)}:{line}. Klasa {klass} nie ma własnej metody {missing}; jedyna podobna metoda tej samej klasy o zgodnych argumentach to {replacement}. Przygotowałem zmianę jednego wywołania self. Kontrola statyczna, nie test wykonania. Zatwierdź zapis."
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
  w.pending[k].update(exact_old=digest(old),trace_attribute067=marker)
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
 m=row.get("trace_attribute067")
 if m is None:return
 try:r=scan(chat,marker=m)
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=m:raise ValueError(STALE)
 if negative.blocked(chat,m["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf-8"),r[2]):raise ValueError(negative.BLOCK)
