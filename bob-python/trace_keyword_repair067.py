"""Private TypeError traceback: one misspelled keyword in an exact local call."""
import ast,re,hashlib
from natural_chat import fold
from pasted_trace065 import parse
from trace_audit052 import locations
from division_trace059 import PY
from function_probe059 import safe
from python_local_import064 import check
from helper_composition066 import module_path
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
from trace_name_repair066 import PREFIX,distance
import negative_lesson065 as negative
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
ERROR=re.compile(r"TypeError: ("+ID+r")\(\) got an unexpected keyword argument '("+ID+r")'(?:\. Did you mean:? '"+ID+r"'\?)?")
LABEL="Napraw błąd argumentu z wklejonego tracebacku (raport nie jest zapisywany)"
BAD="Nie potwierdziłem jednej bezpiecznej poprawki argumentu TypeError. Potrzebuję zgodnego prostego wywołania i jawnej, jednoznacznej lokalnej sygnatury funkcji. Niczego nie zmieniłem."
STALE="Wywołanie, lokalna sygnatura lub zakres projektu zmieniły się podczas kontroli. Wklej aktualny traceback."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
def request(text):
 if not isinstance(text,str) or len(text)>8000:return None
 rows=text.replace("\r\n","\n").split("\n")
 if len(rows)>1 and rows[1]==PY and fold(rows[0]).rstrip(" .!?:") in PREFIX and ERROR.fullmatch(text.strip().splitlines()[-1]):return "\n".join(rows[1:])
 return None
def simple_value(x):
 return isinstance(x,(ast.Name,ast.Constant)) and (not isinstance(x,ast.Constant) or type(x.value) in (str,int,float,bool,type(None)))
def inspect(path,line,fn,missing,fragment,paths,sources):
 source=sources[path];rows=source.splitlines(keepends=True)
 if not 1<=line<=len(rows) or rows[line-1].strip()!=fragment or not rows[line-1].isascii() or len(missing)<4:raise ValueError(BAD)
 tree=check(source);calls=[]
 for n in tree.body:
  if n.lineno!=line:continue
  if isinstance(n,ast.Expr):call=n.value
  elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):call=n.value
  else:raise ValueError(BAD)
  if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name) or call.lineno!=call.end_lineno:raise ValueError(BAD)
  calls.append((n,call))
 if len(calls)!=1:raise ValueError(BAD)
 stmt,call=calls[0];alias=call.func.id
 if any(not simple_value(a) for a in call.args) or any(k.arg is None or not simple_value(k.value) for k in call.keywords):raise ValueError(BAD)
 imp=[]
 for n in tree.body:
  if n is stmt:continue
  if n.lineno>line: # Later module code cannot alter the binding before the observed call.
   continue
  if isinstance(n,ast.ImportFrom) and n.level==0 and len(n.names)==1 and n.names[0].name!="*":
   item=n.names[0]
   if (item.asname or item.name)!=alias or item.name!=fn:raise ValueError(BAD)
   imp.append(n.module)
  elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and simple_value(n.value) and n.targets[0].id!=alias:pass
  else:raise ValueError(BAD)
 if len(imp)!=1:raise ValueError(BAD)
 module=module_path(imp[0],paths,sources)
 # Same actual import search root as caller (root or src); no out-of-directory
 # shadowing. Root module namespace imports remain inert while inspected.
 if path.startswith("src/")!=module.startswith("src/") or "/" in path.removeprefix("src/"):raise ValueError(BAD)
 t=check(sources[module]);defs=[]
 for n in t.body:
  if isinstance(n,ast.FunctionDef):
   a=n.args
   if n.decorator_list or n.returns or a.posonlyargs or a.kwonlyargs or a.vararg or a.kwarg or any(x.annotation for x in a.args) or any(not isinstance(x,ast.Constant) for x in a.defaults):raise ValueError(BAD)
   if n.name==fn:defs.append(n)
  elif isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id!=fn and isinstance(n.value,ast.Constant):pass
  else:raise ValueError(BAD)
 if len(defs)!=1:raise ValueError(BAD)
 f=defs[0];args=f.args
 if f.decorator_list or args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or f.returns or any(a.annotation for a in args.args) or any(not isinstance(a,ast.Constant) for a in args.defaults):raise ValueError(BAD)
 params=[a.arg for a in args.args]
 if len(call.args)>len(params):raise ValueError(BAD)
 used=set(params[:len(call.args)]);bad=[]
 for kw in call.keywords:
  if kw.arg in used:raise ValueError(BAD)
  if kw.arg not in params:bad.append(kw)
  else:used.add(kw.arg)
 if len(bad)!=1 or bad[0].arg!=missing:raise ValueError(BAD)
 options=[p for p in params if p not in used and 1<=distance(p,missing)<=2 and set(params[:len(params)-len(args.defaults)])<=used|{p}]
 if len(options)!=1:raise ValueError(BAD)
 replacement=options[0];kw=bad[0];row=rows[line-1]
 if row[kw.col_offset:kw.col_offset+len(missing)]!=missing:raise ValueError(BAD)
 rows[line-1]=row[:kw.col_offset]+replacement+row[kw.col_offset+len(missing):]
 candidate="".join(rows);kw.arg=replacement
 if ast.dump(check(candidate))!=ast.dump(tree):raise ValueError(BAD)
 return candidate,replacement,module
def scan(chat,trace=None,marker=None):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
 selected=sorted(p for p in paths if p.endswith(".py"))
 if inv["truncated"] or len(selected)>40:raise ValueError(BAD)
 sources={};marks={};size=0
 for p in selected:
  b=read_bytes(w,p);size+=len(b)
  if size>2_000_000:raise ValueError(BAD)
  sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
 if marker is not None:
  path,line,fn,missing=(marker[k] for k in ("path","line","function","missing"))
  if marker["project"]!=project or marker["inventory"]!=digest(str(inv)) or marker["files"]!=marks:raise ValueError(STALE)
  fragment=sources[path].splitlines()[line-1].strip()
 else:
  item,frames=parse(trace);err=ERROR.fullmatch(trace.strip("\n").splitlines()[-1]);ref,fragment=frames[-1]
  if item.name!="TypeError" or not err or not ref.endswith("in <module>"):raise ValueError(BAD)
  hits=locations(ref,inv["files"])
  if len(hits)!=1 or not safe(hits[0][0]):raise ValueError(BAD)
  path,line=hits[0];fn,missing=err.groups()
  marker={"project":project,"inventory":digest(str(inv)),"files":marks,"path":path,"line":line,"function":fn,"missing":missing}
 new,replacement,module=inspect(path,line,fn,missing,fragment,paths,sources)
 if project!=chat.project_key() or inv!=w.list_inventory() or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
 return f"TypeError: zgodny ostatni wiersz {safe_label(path)}:{line}. W lokalnej definicji {safe_label(module)} funkcja {fn} nie ma argumentu {missing}; jedyny pasujący nieużyty parametr to {replacement}. Przygotowałem zmianę jednego argumentu; pozostałe argumenty pasują. Kontrola statyczna, nie test wykonania. Zatwierdź zapis.",path,new,marker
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
  w.pending[k].update(exact_old=digest(old),trace_keyword067=marker)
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
 m=row.get("trace_keyword067")
 if m is None:return
 try:r=scan(chat,marker=m)
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=m:raise ValueError(STALE)
 if negative.blocked(chat,m["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf-8"),r[2]):raise ValueError(negative.BLOCK)
