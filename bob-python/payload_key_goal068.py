"""One local API dictionary producer/consumer disagreement, exact independent cases.
No JSON/network requests, no code execution or imports. Only literal dictionary
values or one of the producer's formal parameters.
"""
import ast,re,math
from contextlib import nullcontext
import diagnosis,helper_composition066 as composer,literal_test_evidence068 as tests
import coding_workflow068 as workflow,negative_lesson065 as negative
import example_repair059 as numeric
from trace_name_repair066 import distance
from project_audit052 import read_bytes,safe_label
from function_probe059 import safe
from program_adapters import safe_path
from python_local_import064 import check
from coding_goal_host068 import authority
STALE=workflow.STALE
HOLD="Potwierdziłem nieistniejące pole lokalnego wyniku, ale nie jedną zgodną poprawkę w niezależnych próbach. Niczego nie zmieniłem."
STOP="Zatrzymałem sprawdzanie lokalnego wyniku. Nie zapisałem pliku."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
KEY=r"[A-Za-z][A-Za-z0-9_]{3,47}"
IMP=re.compile(r"from ("+ID+r") import ("+ID+r")(?: as ("+ID+r"))?")
HEAD=re.compile(r"def ("+ID+r")\(("+ID+r"(?:, *"+ID+r"){0,2})\):")
RET=re.compile(r"[ \t]+return[ \t]+("+ID+r")\(("+ID+r"(?:, *"+ID+r"){0,2})\)\[(['\"])("+KEY+r")\3\]")
def simple_fn(n):
 if not isinstance(n,ast.FunctionDef) or n.decorator_list or n.returns or n.args.defaults or n.args.posonlyargs or n.args.kwonlyargs or n.args.vararg or n.args.kwarg or len(n.body)!=1 or not isinstance(n.body[0],ast.Return) or not 1<=len(n.args.args)<=3 or any(a.annotation for a in n.args.args):raise ValueError(HOLD)
 params=[a.arg for a in n.args.args]
 if len(set(params))!=len(params):raise ValueError(HOLD)
 return params,n.body[0].value
def consumer(source):
 try:
  tree=check(source);rows=[(i,x.rstrip()) for i,x in enumerate(source.splitlines(),1) if x.strip() and not x.lstrip().startswith("#")]
  if len(rows)!=3 or len(tree.body)!=2 or not isinstance(tree.body[0],ast.ImportFrom):return None
  a,h,r=IMP.fullmatch(rows[0][1]),HEAD.fullmatch(rows[1][1]),RET.fullmatch(rows[2][1])
  if not a or not h or not r:return None
  params,v=simple_fn(tree.body[1]);alias=a[3] or a[2]
  args=[x.strip() for x in r[2].split(",")]
  if alias!=r[1] or alias in params or alias==h[1] or args!=params or not isinstance(v,ast.Subscript) or not isinstance(v.value,ast.Call) or not isinstance(v.slice,ast.Constant) or v.slice.value!=r[4]:return None
  return a[1],a[2],params,r[4],rows[2][0],r[3]
 except (ValueError,SyntaxError,RecursionError):return None
def producer(source,name,count):
 try:
  tree=check(source);rows=[x.rstrip() for x in source.splitlines() if x.strip() and not x.lstrip().startswith("#")]
  if len(rows)!=2 or len(tree.body)!=1 or not HEAD.fullmatch(rows[0]) or tree.body[0].name!=name:return None
  params,v=simple_fn(tree.body[0])
  if len(params)!=count or not isinstance(v,ast.Dict) or not 1<=len(v.keys)<=8:return None
  # Only the common lexical subset also supported by Android.
  text=rows[1].strip()
  token=r"(?:['\"][A-Za-z0-9 _.-]{0,96}['\"]|True|False|-?(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?|"+ID+r")"
  pair=r"['\"]"+KEY+r"['\"]\s*:\s*"+token
  if not re.fullmatch(r"return\s+\{\s*"+pair+r"(?:\s*,\s*"+pair+r"){0,7}\s*\}",text):return None
  fields={}
  for k,x in zip(v.keys,v.values):
   if not isinstance(k,ast.Constant) or type(k.value)!=str or not re.fullmatch(KEY,k.value) or k.value in fields:return None
   if isinstance(x,ast.Name) and x.id in params:fields[k.value]=("param",params.index(x.id))
   elif isinstance(x,ast.Constant) and type(x.value) in (str,int,float,bool):fields[k.value]=("literal",tests.literal(x))
   else:return None
  return fields
 except (ValueError,SyntaxError,RecursionError,AttributeError):return None
def same(a,b):
 if type(a) in (int,float) and type(b) in (int,float):return a==b
 return type(a)==type(b) and a==b
def quote_value(source,line,old,quote,new):
 rows=source.splitlines(keepends=True)
 needle="["+quote+old+quote+"]"
 if rows[line-1].count(needle)!=1:return None
 rows[line-1]=rows[line-1].replace(needle,"["+quote+new+quote+"]",1)
 return "".join(rows)
def inspect(goal,paths,sources,project,regular,composed):
 normal=[p for p in sources if not diagnosis.is_test(p)]
 if len(normal)!=2:return None
 rank=diagnosis.rank_sources(list(sources),sources.__getitem__,goal)
 if rank["limited"]:return None
 strong={x["path"] for x in rank["candidates"] if x["score"]>=5}
 hits=[]
 for p in normal:
  if p not in strong:continue
  c=consumer(sources[p])
  if c is None:continue
  module,name,params,missing,line,quote=c
  try:q=composer.module_path(module,paths,sources)
  except (ValueError,TypeError,KeyError):continue
  if q not in normal or q==p:continue
  fields=producer(sources[q],name,len(params))
  if fields is None or missing in fields:continue
  hits.append((p,q,params,missing,line,quote,fields))
 if len(hits)!=1:return None
 p,q,params,missing,line,quote,fields=hits[0]
 head=f"{safe_label(p)}:{line} odczytuje pole {missing} z lokalnego wyniku {safe_label(q)}, lecz producent nie zwraca takiego pola."
 # The established numeric stored/CSV evaluator does not model dictionaries.
 # Hold if other independent case formats exist; do not silently ignore them.
 if numeric.record(regular,project,p) is not None or numeric.record(composed,project,p) is not None or any(n in paths for n in workflow.companion(p,list(sources))):return head+" "+HOLD,None,None
 rows=[];names=[]
 for test_path,body in sorted(sources.items()):
  if not diagnosis.is_test(test_path):continue
  try:r=tests.extract(p,sources[p],test_path,body)
  except (ValueError,TypeError,SyntaxError,RecursionError):return head+" "+HOLD,None,None
  if r is not None:rows.extend(r);names.append(test_path)
  elif re.search(r"\b"+re.escape(p[:-3])+r"\b",body):return head+" "+HOLD,None,None
 def value_key(v):return ("number",float(v)) if type(v) in (int,float) else (type(v).__name__,v)
 if not 3<=len(rows)<=24 or any(len(r)!=len(params)+1 for r in rows) or len({tuple(value_key(v) for v in r[:-1]) for r in rows})<3 or len({value_key(r[-1]) for r in rows})<2:return head+" "+HOLD,None,None
 matches=[]
 for key,(kind,value) in fields.items():
  if not 1<=distance(key,missing)<=2:continue
  if all(same(r[value] if kind=="param" else value,r[-1]) for r in rows):matches.append(key)
 if len(matches)!=1:return head+" "+HOLD,None,None
 key=matches[0];candidate=quote_value(sources[p],line,missing,quote,key)
 if candidate is None or consumer(candidate) is None:return head+" "+HOLD,None,None
 return head+f" Istniejące próby {', '.join(map(safe_label,names))} wskazały jedną nazwę {key}: przed 0/{len(rows)}, po {len(rows)}/{len(rows)}. Zmiana dotyczy tylko odbiorcy; producent i wartości wyniku pozostają bez zmian.",p,candidate
def snapshot(chat):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
 files=sorted(p for p in paths if p.endswith((".py",".gd")))
 normal=[p for p in files if not diagnosis.is_test(p)]
 if inv["truncated"] or len(normal)!=2 or len(files)>12 or any(not p.endswith(".py") or not safe(p) for p in files) or any("/" in p for p in normal):return None
 # Code inventory excludes CSV; explicitly check existing companion metadata.
 for p in normal:
  for n in workflow.companion(p,files):
   try:
    if safe_path(w.root,n,{".csv"}).is_file():paths.add(n)
   except FileNotFoundError:continue
   except (ValueError,OSError):paths.add(n)
 sources={};size=0
 for p in files:
  b=read_bytes(w,p);size+=len(b)
  if size>2_000_000:return None
  sources[p]=b.decode("utf8")
 return project,inv,paths,sources,numeric.stored(chat),composer.stored(chat)
def scan(chat,goal):
 data=snapshot(chat)
 if data is None:return None
 project,inv,paths,sources,regular,composed=data
 r=inspect(goal,paths,sources,project,regular,composed)
 if r is None:return None
 if snapshot(chat)!=data:raise RuntimeError(STALE)
 answer,p,new=r
 mark=None
 if new is not None:mark={"kind":"payload_key068","project":project,"goal":goal,"inventory":workflow.sha(str(inv)),"sources":{k:workflow.sha(v) for k,v in sources.items()},"regular":workflow.sha(regular),"composed":workflow.sha(composed),"path":p,"new":workflow.sha(new)}
 return answer,new,mark
def request(chat,goal,tool,progress=None):
 allow=authority(goal,tool);w=chat.s.w
 if allow is None or w.pending or w.groups or not diagnosis.symptom(goal):return None
 inv=w.list_inventory()
 if inv["truncated"] or len([p for p in inv["files"] if p.endswith((".py",".gd")) and not diagnosis.is_test(p)])!=2:return None
 import research_stop059,goal_contract068 as contract
 window=getattr(research_stop059,"local_goal_window068",lambda:nullcontext(lambda:False))
 k=None;observed=False
 try:
  with window() as stopped:
   if stopped():return chat.result(STOP)
   steps=[{"id":"inspect","tool":"payload_local_evidence","args":{"candidate":allow},"effect":"local_candidate" if allow else "local_read"}]
   if allow:steps.append({"id":"review","tool":"coding_review","args":{},"effect":"review_proposal"})
   plan=contract.build(workflow.sha(goal),chat.project_key(),steps,network="none",max_steps=2)
   r=scan(chat,goal)
   if r is None:return None
   observed=True;answer,new,mark=r
   if stopped():return chat.result(STOP)
   contract.step_result(steps[0],"verified" if new is not None else "inconclusive",{"candidate":new is not None},answer[:1800])
   if new is None or not allow:return chat.result(answer+" Tylko sprawdziłem; nie zapisałem plików ani nie uruchamiałem projektu.")
   old=read_bytes(w,mark["path"]).decode("utf8")
   if negative.blocked(chat,mark["project"],mark["path"],old,new):return chat.result(negative.BLOCK)
   if scan(chat,goal)!=r:raise RuntimeError(STALE)
   if stopped():return chat.result(STOP)
   k=w.propose(mark["path"],new,expected=workflow.sha(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
   if scan(chat,goal)!=r:raise RuntimeError(STALE)
   if negative.blocked(chat,mark["project"],mark["path"],old,new):w.pending.pop(k,None);return chat.result(negative.BLOCK)
   if stopped():w.pending.pop(k,None);return chat.result(STOP)
   w.pending[k].update(exact_old=workflow.sha(old),coding_workflow068=mark)
   contract.step_result(steps[1],"awaiting_approval",{"path":mark["path"],"candidate_sha":mark["new"]},"Odbiorca bez zmian; propozycja wymaga zatwierdzenia.")
   return chat.result(answer+" Zatwierdź jedną zmianę. Nie uruchamiałem projektu.",anchor={"kind":"project_read","project":chat.project_key(),"plan_sha":plan["plan_sha"]})
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return chat.result(negative.UNAVAILABLE)
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return chat.result(STALE)
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError):
  if k:w.pending.pop(k,None)
  return chat.result(HOLD) if observed else None
