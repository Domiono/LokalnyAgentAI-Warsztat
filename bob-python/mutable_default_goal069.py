"""Prove accidental mutable Python default state with actual local sequential assertions.
Only bounded list append/dict set and literal assertions are interpreted; never
import or execute project code.
"""
import ast,json,re
from pathlib import PurePosixPath
from natural_chat import fold
from coding_goal_host068 import authority
from project_audit052 import read_bytes,safe_label
from example_memory059 import digest
from function_probe059 import safe
import diagnosis
HOLD="Nie potwierdziłem jednej bezpiecznej naprawy współdzielonego stanu funkcji Python na podstawie lokalnych prób. Niczego nie zmieniłem."
STALE="Funkcja, próby stanowe lub zakres projektu Python zmieniły się podczas kontroli. Ponów diagnozę."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
HEADER=re.compile(r"def ("+ID+r")\(([^()]{3,160})\):[ \t]*(\r?\n)?")
PARAM=re.compile(r"("+ID+r")[ \t]*=[ \t]*(\[\]|\{\}|None)")
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:python|funkcj\w*|list\w*|slownik\w*|wpis\w*)\b",t) and re.search(r"\b(?:poprzedni\w*|ponown\w*|kolejn\w*|pamieta\w*|narast\w*|reset\w*|wspoldziel\w*|domysln\w*|miesza\w*|stary\w*)\b",t) and re.search(r"\b(?:blad\w*|zle|nie|miesza\w*|narast\w*|pamieta\w*|zostaj\w*|dopisu\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def meaningful(body):
 return [(i,line) for i,line in enumerate(body.splitlines(keepends=True)) if line.strip() and not line.lstrip().startswith("#")]
def parse_function(body):
 if len(body)>12000 or "-----BEGIN " in body or "\0" in body:return None
 try:tree=ast.parse(body)
 except (SyntaxError,ValueError):return None
 if len(tree.body)!=1 or not isinstance(tree.body[0],ast.FunctionDef):return None
 lines=meaningful(body)
 if len(lines) not in (3,5):return None
 h=HEADER.fullmatch(lines[0][1])
 if not h:return None
 segments=h[2].split(",");args=[x.strip() for x in segments[:-1]];p=PARAM.fullmatch(segments[-1].strip())
 if not p or not 1<=len(args)<=2 or any(not re.fullmatch(ID,x) for x in args) or len(set(args+[p[1],h[1]]))!=len(args)+2:return None
 name,col,default=h[1],p[1],p[2];fixed=default=="None"
 if fixed!=(len(lines)==5):return None
 mutation=lines[-2][1];ret=lines[-1][1]
 indent=re.match(r" {2,8}",mutation)
 if not indent:return None
 ident=indent[0]
 if len(args)==1:
  kind="list";mut=re.fullmatch(re.escape(ident+col+".append("+args[0]+")")+r"[ \t]*(?:\r?\n)?",mutation)
 else:
  kind="dict";mut=re.fullmatch(re.escape(ident+col+"["+args[0]+"]")+r"[ \t]*=[ \t]*"+re.escape(args[1])+r"[ \t]*(?:\r?\n)?",mutation)
 if not mut or not re.fullmatch(re.escape(ident+"return "+col)+r"[ \t]*(?:\r?\n)?",ret):return None
 empty="[]" if kind=="list" else "{}"
 if not fixed and default!=empty:return None
 if fixed:
  if not re.fullmatch(re.escape(ident+"if "+col+" is None:")+r"[ \t]*(?:\r?\n)?",lines[1][1]) or not re.fullmatch(re.escape(ident+"    "+col+" = "+empty)+r"[ \t]*(?:\r?\n)?",lines[2][1]):return None
 return {"name":name,"args":args,"col":col,"kind":kind,"fixed":fixed,"header":lines[0][0],"mutation":lines[-2][0],"indent":ident,"empty":empty}
def candidate(body,f):
 lines=body.splitlines(keepends=True);header=lines[f["header"]]
 # Header grammar has exactly one mutable default at the end.
 old=f["empty"];at=header.rfind(old)
 if at<0:raise ValueError(HOLD)
 lines[f["header"]]=header[:at]+"None"+header[at+len(old):]
 newline="\r\n" if lines[f["mutation"]].endswith("\r\n") else "\n"
 indent=f["indent"];col=f["col"]
 lines.insert(f["mutation"],indent+"if "+col+" is None:"+newline+indent+"    "+col+" = "+old+newline)
 new="".join(lines);check=parse_function(new)
 if check is None or not check["fixed"] or any(check[k]!=f[k] for k in ("name","args","col","kind")):raise ValueError(HOLD)
 return new
def literal(node,source,kind=None):
 # JSON-compatible double-quoted strings and integers only, no nested data.
 raw=ast.get_source_segment(source,node)
 if not raw or len(raw)>1000 or "\\" in raw:raise ValueError(HOLD)
 def pairs(p):
  d=dict(p)
  if len(d)!=len(p):raise ValueError(HOLD)
  return d
 value=json.loads(raw,object_pairs_hook=pairs)
 if ast.literal_eval(node)!=value:raise ValueError(HOLD)
 def scalar(x):return type(x)==int and -99_999_999<=x<=99_999_999 or type(x)==str and len(x)<=80 and "\0" not in x
 if kind is None:
  if not scalar(value):raise ValueError(HOLD)
 elif kind=="list":
  if not isinstance(value,list) or len(value)>16 or not all(scalar(x) for x in value):raise ValueError(HOLD)
 elif kind=="dict":
  if not isinstance(value,dict) or len(value)>16 or not all(type(k)==str and scalar(k) and scalar(v) for k,v in value.items()):raise ValueError(HOLD)
 else:raise ValueError(HOLD)
 return value
def test_rows(path,body,module,f):
 try:tree=ast.parse(body)
 except (ValueError,SyntaxError):raise ValueError(HOLD)
 imports=[(d,a) for d in tree.body if isinstance(d,ast.ImportFrom) and d.level==0 and d.module==module for a in d.names if a.name in (f["name"],"*")]
 if not imports:return None
 if len(imports)!=1 or imports[0][1].name!=f["name"] or len(imports[0][0].names)!=1 or tree.body[0] is not imports[0][0] or imports[0][0].lineno!=imports[0][0].end_lineno:raise ValueError(HOLD)
 alias=imports[0][1].asname or f["name"];out=[];test_names=set();physical=body.splitlines()
 for block in tree.body:
  if block is imports[0][0]:continue
  if not isinstance(block,ast.FunctionDef) or not block.name.startswith("test_") or block.name==alias or block.name in test_names or block.decorator_list or block.returns is not None or block.args.args or block.args.posonlyargs or block.args.vararg or block.args.kwonlyargs or block.args.kwarg:raise ValueError(HOLD)
  test_names.add(block.name)
  if not re.fullmatch(r"def "+re.escape(block.name)+r"\(\):[ \t]*",physical[block.lineno-1]):raise ValueError(HOLD)
  rows=[];names=set();indent=None
  for st in block.body:
   if st.lineno!=st.end_lineno:raise ValueError(HOLD)
   line=physical[st.lineno-1];match=re.match(r" {2,8}",line)
   if not match or len(match[0])!=st.col_offset or (indent is not None and indent!=match[0]):raise ValueError(HOLD)
   indent=match[0]
   if line.encode("utf8")[st.end_col_offset:].strip():raise ValueError(HOLD)
   if isinstance(st,ast.Assign) and len(st.targets)==1 and isinstance(st.targets[0],ast.Name):
    name=st.targets[0].id
    if not re.fullmatch(ID,name) or name in names or name==alias:raise ValueError(HOLD)
    names.add(name);rows.append(("assign",name,literal(st.value,body,f["kind"])));continue
   if not isinstance(st,ast.Assert) or st.msg is not None or not isinstance(st.test,ast.Compare) or len(st.test.ops)!=1 or not isinstance(st.test.ops[0],ast.Eq):raise ValueError(HOLD)
   left=st.test.left;expected=literal(st.test.comparators[0],body,f["kind"])
   if isinstance(left,ast.Name) and left.id in names:rows.append(("assert_collection",left.id,expected))
   elif isinstance(left,ast.Call) and isinstance(left.func,ast.Name) and left.func.id==alias and not left.keywords and len(left.args) in (len(f["args"]),len(f["args"])+1):
    values=[literal(x,body) for x in left.args[:len(f["args"])]]
    if f["kind"]=="dict" and type(values[0])!=str:raise ValueError(HOLD)
    if len(left.args)==len(f["args"]):rows.append(("default",values,expected))
    else:
     collection=left.args[-1]
     if not isinstance(collection,ast.Name) or collection.id not in names:raise ValueError(HOLD)
     rows.append(("explicit",values,collection.id,expected))
   else:raise ValueError(HOLD)
  if not rows or len(rows)>30:raise ValueError(HOLD)
  out.append(rows)
 if not out or sum(map(len,out))>60:raise ValueError(HOLD)
 return out
def clone(v):return list(v) if isinstance(v,list) else dict(v)
def score(f,tests,fixed):
 shared=[] if f["kind"]=="list" else {};out=[];default_values=set();multi=False;explicit_verified=False
 for rows in tests:
  vars={};calls=0;explicit=set()
  for row in rows:
   if row[0]=="assign":vars[row[1]]=clone(row[2]);continue
   if row[0]=="assert_collection":
    out.append((row[0],vars[row[1]]==row[2]));explicit_verified|=row[1] in explicit;continue
   if row[0]=="default":
    values=row[1];default_values.add(tuple(values));calls+=1
    col=([] if f["kind"]=="list" else {}) if fixed else shared;expected=row[2]
   else:values=row[1];col=vars[row[2]];explicit.add(row[2]);expected=row[3]
   if f["kind"]=="list":col.append(values[0])
   else:col[values[0]]=values[1]
   if len(col)>60:raise ValueError(HOLD)
   out.append((row[0],col==expected))
  multi|=calls>=2
 return out,multi and len(default_values)>=2 and explicit_verified
def inspect(sources):
 tests=sorted(p for p in sources if diagnosis.is_test(p));matches=[]
 if not tests:return None
 for path,body in sorted(sources.items()):
  if path in tests:continue
  f=parse_function(body)
  if f is None:continue
  module=".".join(PurePosixPath(path).with_suffix("").parts)
  # Package root has to be a conventional explicit import scope.
  parts=path.split("/")
  if len(parts)>1 and any(sources.get("/".join(parts[:i])+ "/__init__.py","missing").strip() for i in range(1,len(parts))):continue
  related=[]
  for t in tests:
   r=test_rows(t,sources[t],module,f)
   if r:related.extend(r)
  if not related:continue
  if sum(map(len,related))>120:raise ValueError(HOLD)
  baseline,proof=score(f,related,f["fixed"])
  if not proof or len(baseline)<4:raise ValueError(HOLD)
  if all(ok for _,ok in baseline):
   if f["fixed"]:continue
   raise ValueError(HOLD)
  if f["fixed"] or any(not ok and k!="default" for k,ok in baseline):raise ValueError(HOLD)
  after,_=score(f,related,True)
  if not all(ok for _,ok in after):raise ValueError(HOLD)
  new=candidate(body,f);matches.append((path,f,new,baseline,after))
 if not matches:return None
 if len(matches)!=1:raise ValueError(HOLD)
 path,f,new,before,after=matches[0]
 return f"W {safe_label(path)} funkcja {f['name']} używa jednej wspólnej {'listy' if f['kind']=='list' else 'mapy'} jako wartości domyślnej. Lokalne próby powtórnych wywołań potwierdzają mieszanie poprzednich wpisów. Przed poprawką {sum(ok for _,ok in before)}/{len(before)}, po zmianie {len(after)}/{len(after)} prób; jawnie przekazana kolekcja nadal zmienia się tak jak wcześniej. Tworzę nową kolekcję tylko wtedy, gdy jej nie podano. Nie uruchamiałem kodu.",path,new
def facts(chat):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory()
 if inv["truncated"]:return project,{},True
 paths=sorted(p for p in inv["files"] if p.endswith(".py"))
 if not any(diagnosis.is_test(p) for p in paths):return None
 if len(paths)>60 or any(not safe(p) for p in paths):return project,{},True
 raw={p:read_bytes(w,p) for p in paths}
 if sum(map(len,raw.values()))>1_000_000:return project,{},True
 sources={p:b.decode("utf8") for p,b in raw.items()}
 if chat.project_key()!=project or w.list_inventory()!=inv or any(read_bytes(w,p)!=b for p,b in raw.items()):raise RuntimeError(STALE)
 return project,sources,False
def scan(chat,goal):
 f=facts(chat)
 if f is None:return None
 project,sources,lim=f
 if lim:return HOLD,None,None,None
 try:r=inspect(sources)
 except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError):return HOLD,None,None,None
 if r is None:return None
 answer,p,new=r
 if facts(chat)!=f:raise RuntimeError(STALE)
 return answer,p,new,{"project":project,"goal":goal,"files":{q:digest(s) for q,s in sources.items()},"path":p,"new":digest(new)}
def guard(chat,p,new,m):
 import negative_lesson065 as n
 if n.blocked(chat,m["project"],p,read_bytes(chat.s.w,p).decode("utf8"),new):raise ValueError(n.BLOCK)
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan(chat,goal)
  if r is None:return None
  answer,p,new,m=r
  if new is None or not authority(goal,"diagnosis"):return answer+" Nie zapisałem pliku."
  guard(chat,p,new,m);old=read_bytes(w,p).decode("utf8")
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  w.pending[k].update(mutable_default069=m,exact_old=digest(old));verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("mutable_default069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3] is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 guard(chat,r[1],r[2],m)
