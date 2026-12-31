"""Repair a unique plain two-module Python import cycle with one type-only edge.
The selected subset is deliberately bounded; project modules are never imported.
"""
import ast,re,keyword
from natural_chat import fold
from coding_goal_host068 import authority
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
from function_probe059 import safe
from project_import_audit065 import resolve
from python_startup062 import STD
from cwd_path_goal069 import allowed
from python_cycles063 import request as legacy_request
HOLD="Nie potwierdziłem jednego cyklu importów Python z zależnością używaną wyłącznie w adnotacji typu. Niczego nie zmieniłem."
STALE="Moduły, graf importów lub zakres projektu zmienił się podczas kontroli cyklu. Ponów diagnozę."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
IMP=re.compile(r"from ("+ID+r") import ("+ID+r")(?: as ("+ID+r"))?")
DEF=re.compile(r"def ("+ID+r")\(([^()]*)\)(?: -> ("+ID+r"))?:")
PARAM=re.compile(r"("+ID+r")(?:[ ]*:[ ]*("+ID+r"))?")
CLASS=re.compile(r"class ("+ID+r"):")
EXPR=r"(?:"+ID+r"(?:\."+ID+r")?|[-]?(?:0|[1-9][0-9]{0,7})|'[A-Za-z0-9 _-]{0,60}'|\"[A-Za-z0-9 _-]{0,60}\")"
RET=re.compile(r"    return ("+EXPR+r")(?:(\()("+EXPR+r"(?:, "+EXPR+r")*)?\))?")
RISK=re.compile(r"\b(?:get_type_hints|__annotations__|__import__|import_module|eval|exec|globals|locals|inspect|dataclass|pydantic|TYPE_CHECKING)\b")
def request(goal):
 if not isinstance(goal,str) or len(goal)>300 or allowed(goal) is None or legacy_request(goal):return False
 t=fold(goal)
 return bool(re.search(r"\b(?:python|program\w*|aplikacj\w*|skrypt\w*|modul\w*)\b",t) and re.search(r"\b(?:import\w*|modul\w*)\b",t) and re.search(r"\b(?:cykl\w*|zapetla\w*|wzajemn\w*|circular|petl\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def ok_id(s):return bool(s and re.fullmatch(ID,s) and not keyword.iskeyword(s) and s not in ("TYPE_CHECKING","__future__","__annotations__","int","str","float","bool"))
def masked_ids(s):return re.findall(ID,re.sub(r"""'[^']*'|"[^"]*" """.strip(),"",s))
def parse(body):
 if len(body)>12000 or not body.isascii() or "\0" in body or "\r" in body.replace("\r\n","") or "-----BEGIN " in body or RISK.search(body):return None
 lines=body.splitlines(keepends=True)
 rows=[(i,x.rstrip("\r\n")) for i,x in enumerate(lines) if x.strip() and not x.lstrip().startswith("#")]
 if len(rows)<3:return None
 imp=IMP.fullmatch(rows[0][1])
 if not imp:return None
 mod,symbol,alias=imp[1],imp[2],imp[3] or imp[2]
 if not all(ok_id(x) for x in (mod,symbol,alias)) or mod in STD:return None
 i=1;definitions={};ann=runtime=0
 while i<len(rows):
  head=rows[i][1]
  if i+1>=len(rows):return None
  tail=rows[i+1][1];d=DEF.fullmatch(head);c=CLASS.fullmatch(head)
  if d:
   name=d[1];fields=[] if not d[2] else [PARAM.fullmatch(x.strip()) for x in d[2].split(",")]
   if any(x is None or not ok_id(x[1]) or x[2] and not (ok_id(x[2]) or x[2] in ("int","str","float","bool")) for x in fields):return None
   params=[x[1] for x in fields];types=[x[2] for x in fields]+[d[3]]
   if len(params)!=len(set(params)) or alias in params or any(x is not None and x not in (alias,"int","str","float","bool","None") for x in types):return None
   ann+=types.count(alias);r=RET.fullmatch(tail)
   if not r:return None
   runtime+=masked_ids(tail).count(alias)
   kind="def"
  elif c:
   name=c[1];kind="class"
   if tail!="    pass":return None
  else:return None
  if not ok_id(name) or name in definitions or name==alias:return None
  definitions[name]=kind;i+=2
 if not definitions or len(definitions)>12:return None
 try:tree=ast.parse(body)
 except SyntaxError:return None
 # The regular shape disallows decorators, defaults, compound statements and assignments.
 # Confirm the complete parsed top-level sequence and all uses of the bound import.
 if len(tree.body)!=len(definitions)+1 or not isinstance(tree.body[0],ast.ImportFrom):return None
 observed_ann=observed_body=0
 for node in tree.body[1:]:
  if isinstance(node,ast.FunctionDef):
   if node.decorator_list or node.args.defaults or node.args.kw_defaults or len(node.body)!=1 or not isinstance(node.body[0],ast.Return):return None
   observed_ann+=sum(isinstance(x,ast.Name) and x.id==alias for x in [a.annotation for a in node.args.args]+[node.returns])
   observed_body+=sum(isinstance(x,ast.Name) and x.id==alias for x in ast.walk(node.body[0]))
  elif not isinstance(node,ast.ClassDef) or len(node.body)!=1 or not isinstance(node.body[0],ast.Pass):return None
 if observed_ann!=ann or observed_body!=runtime:return None
 return {"module":mod,"symbol":symbol,"alias":alias,"line":rows[0][0],"ann":ann,"runtime":runtime,"definitions":definitions}
def replacement(body,f):
 lines=body.splitlines(keepends=True);i=f["line"];old=lines[i];nl="\r\n" if old.endswith("\r\n") else "\n"
 lines[i]="from typing import TYPE_CHECKING"+nl+"if TYPE_CHECKING:"+nl+"    "+old
 alias=f["alias"]
 for j,row in enumerate(lines):
  if DEF.fullmatch(row.rstrip("\r\n")):
   lines[j]=re.sub(r"(:[ ]*| -> )"+re.escape(alias)+r"(?=[,) :])",lambda m:m[1]+'"'+alias+'"',row)
 new="".join(lines)
 try:before=ast.parse(body);after=ast.parse(new)
 except SyntaxError:raise ValueError(HOLD)
 if len(after.body)!=len(before.body)+1 or not isinstance(after.body[0],ast.ImportFrom) or after.body[0].module!="typing" or [x.name for x in after.body[0].names]!=["TYPE_CHECKING"] or not isinstance(after.body[1],ast.If) or not isinstance(after.body[1].test,ast.Name) or after.body[1].test.id!="TYPE_CHECKING" or after.body[1].orelse or len(after.body[1].body)!=1 or ast.dump(after.body[1].body[0])!=ast.dump(before.body[0]):raise ValueError(HOLD)
 count=0
 for n in before.body[1:]:
  if not isinstance(n,ast.FunctionDef):continue
  for a in n.args.args:
   if isinstance(a.annotation,ast.Name) and a.annotation.id==alias:a.annotation=ast.Constant(alias);count+=1
  if isinstance(n.returns,ast.Name) and n.returns.id==alias:n.returns=ast.Constant(alias);count+=1
 if count!=f["ann"] or [ast.dump(x) for x in before.body[1:]]!=[ast.dump(x) for x in after.body[2:]]:raise ValueError(HOLD)
 return new
def select(sources,paths):
 if any(q=="typing.py" or q.endswith("/typing.py") or q=="typing/__init__.py" or q.endswith("/typing/__init__.py") or q=="__future__.py" or q.endswith("/__future__.py") for q in paths):return None
 if any(RISK.search(s) for s in sources.values()):return None
 facts={p:parse(s) for p,s in sources.items()};found=[]
 for p,f in sorted(facts.items()):
  if not f or f["ann"]<1 or f["runtime"]!=0:continue
  kind,dest=resolve(paths,p,f["module"])
  if kind!="found" or dest==p or not facts.get(dest):continue
  g=facts[dest]
  if g["runtime"]<1 or g["ann"] or g["definitions"].get(f["symbol"])!="class" or f["definitions"].get(g["symbol"])!="def":continue
  back,target=resolve(paths,dest,g["module"])
  if back!="found" or target!=p:continue
  # Only conventional root modules or same src/ root; no implicit package init.
  root=lambda x:x.startswith("src/") and "/" not in x[4:] or "/" not in x
  if not root(p) or not root(dest) or p.startswith("src/")!=dest.startswith("src/"):continue
  new=replacement(sources[p],f)
  found.append((p,dest,new,f,g))
 return found[0] if len(found)==1 else None
def scan(chat,goal):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"]);selected=sorted(p for p in paths if p.endswith(".py"))
 if inv["truncated"] or len(selected)>60 or any(not safe(p) for p in selected):raise ValueError(HOLD)
 sources={p:read_bytes(w,p).decode("utf-8") for p in selected}
 if sum(len(s) for s in sources.values())>1_000_000:raise ValueError(HOLD)
 r=select(sources,paths)
 if r is None:return None
 p,dest,new,f,g=r
 if chat.project_key()!=project or w.list_inventory()!=inv or any(read_bytes(w,q).decode("utf-8")!=s for q,s in sources.items()):raise RuntimeError(STALE)
 m={"project":project,"goal":goal,"paths":digest(str(sorted(paths))),"sources":{q:digest(s) for q,s in sources.items()},"path":p,"new":digest(new)}
 answer=f"Potwierdziłem lokalny cykl importów {safe_label(p)}:{f['line']+1} → {safe_label(dest)}:{g['line']+1} → {safe_label(p)}. Import {f['symbol']} w pierwszym pliku występuje wyłącznie w adnotacji typu ({f['ann']} użyć), drugi import jest używany przy wykonaniu i pozostaje. Przeniosę pierwszy pod TYPE_CHECKING i zapiszę tylko tę adnotację jako odsyłacz tekstowy; pozostałe adnotacje pozostają bez zmian. W tym grafie usuwa to jedną krawędź cyklu; nie testowałem dynamicznego odczytu typów ani uruchomienia projektu."
 return answer,p,new,m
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
  w.pending[k].update(type_cycle069=m,exact_old=digest(old));verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("type_cycle069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 guard(chat,r[1],r[2],m)
