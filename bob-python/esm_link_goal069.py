"""Local ESM interface diagnosis and exact facade export repair.
Node VM modules are parsed and linked only; evaluation is never invoked.
"""
import json,os,posixpath,re,shutil,subprocess,tempfile
from pathlib import Path
from natural_chat import fold
from coding_goal_host068 import authority
from android_id_goal069 import lexical
from android_theme_goal069 import read_bytes
from program_adapters import safe_path
from example_memory059 import digest
from project_audit052 import safe_label
HOLD="Nie potwierdziłem jednego bezpiecznego rozwiązania interfejsu modułów JavaScript. Zakres eksportów lub zależności jest niejednoznaczny. Niczego nie zmieniłem."
STALE="Moduły JavaScript, eksporty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę."
ID=r"[A-Za-z_$][A-Za-z0-9_$]{0,80}"
ITEM=re.compile(r"("+ID+r")(?:[ \t\r\n]+as[ \t\r\n]+("+ID+r"))?")
IMP=re.compile(r"\bimport[ \t\r\n]*\{([^{}]{1,1000})\}[ \t\r\n]*from[ \t\r\n]*(['\"])([./A-Za-z0-9_-]+\.js)\2[ \t]*;")
EXPL=re.compile(r"\bexport[ \t\r\n]*\{([^{}]{1,1000})\}[ \t]*;")
EXPDECL=re.compile(r"\bexport[ \t\r\n]+(?:(?:async[ \t]+)?function|class)[ \t\r\n]+("+ID+r")\b")
EXPCONST=re.compile(r"\bexport[ \t\r\n]+const[ \t\r\n]+("+ID+r")[ \t]*=[ \t]*(?:[+-]?[0-9]{1,14}(?:\.[0-9]{1,8})?|true|false|null|\"[^\"\\\r\n]{0,200}\"|'[^'\\\r\n]{0,200}')[ \t]*;")
SKIP={".git",".idea","node_modules","dist","build","out"}
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:javascript|js|modul\w*|stron\w*|aplikacj\w*)\b",t) and re.search(r"\b(?:import\w*|eksport\w*|export\w*|modul\w*|podziel\w*|rozdziel\w*)\b",t) and re.search(r"\b(?:blad\w*|nie uruchamia\w*|nie dziala|nie startuje|nie laduje\w*|brak\w*|nie widzi)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def relevant(p):
 return p.lower().endswith((".js",".mjs",".cjs",".ts",".tsx",".jsx")) or p.rsplit("/",1)[-1] in ("package.json","package-lock.json","yarn.lock","pnpm-lock.yaml")
def inventory(w):
 out=[];count=0
 for base,dirs,files in os.walk(w.root,followlinks=False):
  for d in list(dirs):
   if d in SKIP:dirs.remove(d);continue
   rel=(Path(base)/d).relative_to(w.root).as_posix()
   try:safe_path(w.root,rel,must_exist=False)
   except (ValueError,OSError):return [],True
  for n in files:
   count+=1
   if count>3000:return [],True
   rel=(Path(base)/n).relative_to(w.root).as_posix()
   if not relevant(rel):continue
   try:safe_path(w.root,rel)
   except (ValueError,OSError):return [],True
   out.append(rel)
   if len(out)>60:return [],True
 return sorted(out),False
def manifest_ok(sources):
 if "package.json" not in sources:return False
 try:
  def pairs(p):
   d=dict(p)
   if len(d)!=len(p):raise ValueError(HOLD)
   return d
  x=json.loads(sources["package.json"],object_pairs_hook=pairs)
  return isinstance(x,dict) and x.get("type")=="module" and set(x)<={"name","type","version","private","description","scripts","license","author"} and all(isinstance(s,str) for s in x.get("scripts",{}).values())
 except (TypeError,AttributeError,ValueError):return False
def resolve(path,ref,files):
 if not ref.startswith(("./","../")) or "\\" in ref or "//" in ref:return None
 target=posixpath.normpath(posixpath.join(posixpath.dirname(path),ref))
 return target if target in files and not target.startswith("../") else None
def items(text,importing):
 out=[];seen=set()
 for x in text.split(","):
  m=ITEM.fullmatch(x.strip())
  if not m:raise ValueError(HOLD)
  a,b=m[1],m[2] or m[1]
  if b in seen:raise ValueError(HOLD)
  seen.add(b);out.append((a,b))
 if not 1<=len(out)<=30:raise ValueError(HOLD)
 return out
def parsed(body):
 if len(body)>80000 or "-----BEGIN " in body or "\0" in body:raise ValueError(HOLD)
 clean=lexical(body)
 # Hold template bodies, regex/division ambiguity, dynamic imports/require,
 # wildcard/default exports, and computed module specifiers on mobile proof.
 if "`" in clean or "/" in clean or re.search(r"\b(?:require|eval|Function)\s*\(",clean):raise ValueError(HOLD)
 top={};stack=[]
 for i,c in enumerate(clean):
  if c in "{([":stack.append(c)
  elif c in "})]":
   if not stack or stack.pop()!={"}":"{",")":"(","]":"["}[c]:raise ValueError(HOLD)
  elif c in "ie" and not stack:top[i]=True
 if stack:raise ValueError(HOLD)
 imports=[];exports={};cover=[];lists=[];bindings=set()
 for token in re.finditer(r"\b(?:import|export)\b",clean):
  i=token.start()
  if i not in top:raise ValueError(HOLD)
  if token[0]=="import":
   m=IMP.match(body,i)
   if not m or clean[m.start():m.start()+6]!="import":raise ValueError(HOLD)
   row=items(m[1],True)
   if any(b in bindings for _,b in row):raise ValueError(HOLD)
   bindings.update(b for _,b in row);imports.append((m[3],row));cover.append((m.start(),m.end()))
  else:
   m=EXPL.match(clean,i)
   if m:
    row=items(m[1],False);lists.append((m.start(1),m.end(1),row));cover.append((m.start(),m.end()))
   else:
    m=EXPDECL.match(clean,i) or EXPCONST.match(body,i)
    if not m:raise ValueError(HOLD)
    row=[(m[1],m[1])]
   for local,exposed in row:
    if exposed in exports:raise ValueError(HOLD)
    exports[exposed]=local
 rest=list(clean)
 for a,b in cover:
  for i in range(a,b):rest[i]=" "
 facade=not "".join(rest).strip() and len(lists)==1 and bool(imports)
 return {"imports":imports,"exports":exports,"lists":lists,"facade":facade}
def graph(sources):
 files={p for p in sources if p.endswith(".js")}
 if not 3<=len(files)<=30:return None
 if set(sources)!=(files|{"package.json"}) or not manifest_ok(sources) or len({p.casefold() for p in files})!=len(files):raise ValueError(HOLD)
 units={p:parsed(sources[p]) for p in sorted(files)}
 missing=[]
 for p,u in units.items():
  local=set()
  for ref,row in u["imports"]:
   q=resolve(p,ref,files)
   if q is None or q==p:raise ValueError(HOLD)
   for name,binding in row:
    if binding in local:raise ValueError(HOLD)
    local.add(binding)
    if name not in units[q]["exports"]:missing.append((p,q,name))
 return units,missing
def inspect(sources):
 g=graph(sources)
 if g is None:return None
 units,missing=g
 if not missing:return None
 target=missing[0][1];names=sorted({x[2] for x in missing})
 if any(q!=target for _,q,_ in missing) or not 1<=len(names)<=4:raise ValueError(HOLD)
 facade=units[target]
 if not facade["facade"]:raise ValueError(HOLD)
 # A facade is only import declarations plus one explicit export list. Every
 # new public name is an already existing imported local binding, and each
 # provider already has at least one exported sibling in this facade.
 bind={}
 for ref,row in facade["imports"]:
  q=resolve(target,ref,set(units))
  for src,local in row:bind[local]=(q,src)
 existing=set(facade["exports"].values())
 if any(local not in bind for local in existing):raise ValueError(HOLD)
 for name in names:
  if name not in bind or name in facade["exports"]:raise ValueError(HOLD)
  q,original=bind[name]
  if original not in units[q]["exports"] or not any(bind[x][0]==q for x in existing):raise ValueError(HOLD)
 a,b,_=facade["lists"][0];before=sources[target]
 # Keep trailing whitespace immediately before the closing brace unchanged.
 end=b
 while end>a and before[end-1].isspace():end-=1
 new=before[:end]+", "+", ".join(names)+before[end:]
 check=graph({**sources,target:new})
 if check is None or check[1]:raise ValueError(HOLD)
 return target,new,names,sorted({p for p,_,_ in missing})
# Only this constant script is executed. User source is data parsed by VM module
# compiler and linked through an exact local allowlist. It is never evaluated.
LINKER=r"""
const vm=require('node:vm'),path=require('node:path').posix,fs=require('node:fs');
(async()=>{let stage='parse';try{
 const src=JSON.parse(fs.readFileSync(0,'utf8')),ctx=vm.createContext(Object.create(null),{codeGeneration:{strings:false,wasm:false}}),mods=new Map();
 for(const [id,body] of Object.entries(src))mods.set(id,new vm.SourceTextModule(body,{context:ctx,identifier:id}));
 stage='link';
 const link=(spec,ref)=>{if(!spec.startsWith('./')&&!spec.startsWith('../'))throw Error('external');const q=path.normalize(path.join(path.dirname(ref.identifier),spec));if(!mods.has(q))throw Error('missing');return mods.get(q);};
 for(const m of mods.values())if(m.status==='unlinked')await m.link(link);
 if([...mods.values()].some(m=>m.status!=='linked'))throw Error('unlinked');
 console.log(JSON.stringify({stage:'linked'}));
 }catch(e){console.log(JSON.stringify({stage,error:e.name}));}
})()
"""
def link_copy(sources):
 node=shutil.which("node")
 if not node:return None
 env={k:v for k,v in os.environ.items() if k not in ("NODE_OPTIONS","NODE_PATH","NODE_EXTRA_CA_CERTS")}
 try:
  with tempfile.TemporaryDirectory(prefix="bob-esmlink069-") as root:
   p=subprocess.run([node,"--experimental-vm-modules","--max-old-space-size=128","-e",LINKER],input=json.dumps({n:s for n,s in sources.items() if n.endswith(".js")}).encode(),capture_output=True,env=env,cwd=root,timeout=20)
  if p.returncode!=0 or len(p.stdout)>1000:raise ValueError(HOLD)
  r=json.loads(p.stdout)
  if r=={"stage":"linked"}:return "linked"
  if r=={"stage":"link","error":"SyntaxError"}:return "link_error"
  raise ValueError(HOLD)
 except (OSError,subprocess.SubprocessError,ValueError,TypeError):raise ValueError(HOLD)
def facts(chat):
 w=chat.s.w;project=chat.project_key();paths,limit=inventory(w)
 if not any(p.endswith(".js") for p in paths):return None if not limit else (project,{},True)
 if limit:return project,{},True
 raw={p:read_bytes(w,p) for p in paths}
 if sum(map(len,raw.values()))>1_000_000:return project,{},True
 sources={p:b.decode("utf8") for p,b in raw.items()}
 if chat.project_key()!=project or inventory(w)!=(paths,limit) or any(read_bytes(w,p)!=b for p,b in raw.items()):raise RuntimeError(STALE)
 return project,sources,False
def scan(chat,goal,compiler=False):
 f=facts(chat)
 if f is None:return None
 project,sources,lim=f
 if lim:return HOLD,None,None,None
 try:r=inspect(sources)
 except (ValueError,OSError,TypeError,KeyError):return HOLD,None,None,None
 if r is None:return None
 p,new,names,callers=r;compiled=None
 if compiler:
  before=link_copy(sources)
  if before is not None:
   if before!="link_error" or link_copy({**sources,p:new})!="linked":return HOLD,None,None,None
   compiled=True
  else:compiled=False
 if facts(chat)!=f:raise RuntimeError(STALE)
 answer=f"W {len(callers)} plikach modułów JavaScript kod oczekuje eksportów {', '.join(names)} z {safe_label(p)}. Ten moduł już importuje te lokalne elementy kodu, lecz nie udostępnia ich w istniejącym interfejsie. Proponuję dopisać tylko brakujące nazwy eksportów, bez zmiany kodu funkcji ani plików wywołujących. "
 answer+=("Node: połączenie modułów przed zmianą nie działa, po zmianie działa. Nie uruchamiałem kodu." if compiled else "Graf lokalnych eksportów po zmianie jest spójny. Nie potwierdziłem połączenia w Node ani działania aplikacji.")
 marker={"project":project,"goal":goal,"files":{q:digest(s) for q,s in sources.items()},"path":p,"new":digest(new),"compiled":compiled}
 return answer,p,new,marker
def guard(chat,p,new,m):
 import negative_lesson065 as n
 if n.blocked(chat,m["project"],p,read_bytes(chat.s.w,p).decode("utf8"),new):raise ValueError(n.BLOCK)
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan(chat,goal,True)
  if r is None:return None
  answer,p,new,m=r
  if new is None or not authority(goal,"diagnosis"):return answer+" Nie zapisałem pliku."
  guard(chat,p,new,m)
  old=read_bytes(w,p).decode("utf8")
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  w.pending[k].update(esm_link069=m,exact_old=digest(old));verify(chat,w.pending[k])
  return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("esm_link069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3] is None:raise ValueError(STALE)
 current=r[3];current["compiled"]=m["compiled"]
 if current!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 guard(chat,r[1],r[2],m)
