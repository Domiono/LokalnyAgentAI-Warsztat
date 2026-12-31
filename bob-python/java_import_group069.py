"""Coordinated Java import relocation on a bounded exact local source graph.
No Gradle, annotation processors, dependencies, project execution, or uploads.
"""
import os,re,tempfile,subprocess,hashlib,shutil
from pathlib import Path
from natural_chat import fold
from coding_goal_host068 import authority
from android_id_goal069 import lexical
from android_theme_goal069 import MANIFESTS,gradle_ok,read_bytes
from program_adapters import safe_path,clean_part
from example_memory059 import digest
from project_audit052 import safe_label
HOLD="Nie potwierdziłem jednej wspólnej naprawy importów Java. Zakres klas, zależności lub kompilacja są niejednoznaczne. Niczego nie zmieniłem."
STALE="Klasy, importy lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę."
FQN=r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+"
PACKAGE=re.compile(r"(?m)^[ \t]*package[ \t]+("+FQN+r")[ \t]*;")
IMPORT=re.compile(r"(?m)^[ \t]*import[ \t]+("+FQN+r")[ \t]*;")
CLASS=re.compile(r"\bpublic[ \t]+(?:(?:final|abstract)[ \t]+)?(?:class|interface|enum)[ \t]+([A-Z][A-Za-z0-9_]*)\b")
ANYCLASS=re.compile(r"\b(?:class|interface|enum)[ \t]+[A-Za-z][A-Za-z0-9_]*\b")
SKIP={".git",".gradle",".idea","build","out","node_modules"}
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:java|android|apk|klas\w*|pakiet\w*)\b",t) and re.search(r"\b(?:import\w*|pakiet\w*|przenios\w*|przenies\w*|nie znajduje klas\w*|nie widzi klas\w*)\b",t) and re.search(r"\b(?:nie kompiluje\w*|nie chce sie zbudowac|nie buduje\w*|blad\w*|nie znajduje|nie widzi|nie dziala)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def relevant(p):
 return p.lower().endswith((".java",".kt",".kts",".gradle",".groovy",".jar",".aar",".class",".scala")) or p.rsplit("/",1)[-1] in ("AndroidManifest.xml","pom.xml","module-info.java")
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
def parse_sources(sources):
 files={p:s for p,s in sources.items() if p.endswith(".java")}
 if not 3<=len(files)<=30:return None
 extra={p for p in sources if p not in files};man=[p for p in extra if p.endswith("AndroidManifest.xml")]
 if extra:
  if len(man)!=1 or man[0] not in MANIFESTS or not gradle_ok(list(sources),sources,man[0]) or any(not p.endswith((".gradle","AndroidManifest.xml")) for p in extra):raise ValueError(HOLD)
 graph={};roots=set();simple={}
 for p,body in sorted(files.items()):
  if len(body)>80000 or "-----BEGIN " in body or "\0" in body:raise ValueError(HOLD)
  clean=lexical(body);pkg=PACKAGE.findall(clean);cls=CLASS.findall(clean)
  if len(pkg)!=1 or len(cls)!=1 or len(ANYCLASS.findall(clean))!=1 or len(re.findall(r"\bpackage\b",clean))!=1:raise ValueError(HOLD)
  if re.search(r"@(?!(?:Override|Deprecated|SuppressWarnings)\b)",clean) or re.search(r"\b(?:AbstractProcessor|javax\.annotation\.processing|javax\.tools|com\.sun\.source|jdk\.compiler)\b",clean):raise ValueError(HOLD)
  decl=CLASS.search(clean)
  depth=0
  for i,c in enumerate(clean):
   if i==decl.start() and depth!=0:raise ValueError(HOLD)
   if c=="{":depth+=1
   elif c=="}":depth-=1
   if depth<0:raise ValueError(HOLD)
  if depth!=0:raise ValueError(HOLD)
  # Strict explicit imports only; wildcard/static imports, multiple declarations,
  # generated R classes and source/module variants are intentionally not guessed.
  hits=list(IMPORT.finditer(clean))
  if len(hits)!=len(re.findall(r"\bimport\b",clean)) or len({m[1].rsplit(".",1)[-1] for m in hits})!=len(hits):raise ValueError(HOLD)
  suffix=pkg[0].replace(".","/")+"/"+cls[0]+".java"
  if not p.endswith(suffix) or (len(p)>len(suffix) and p[-len(suffix)-1]!="/"):raise ValueError(HOLD)
  root=p[:-len(suffix)];roots.add(root)
  if root not in ("","src/","src/main/java/","app/src/main/java/"):raise ValueError(HOLD)
  fq=pkg[0]+"."+cls[0]
  if fq in graph or fq.startswith(("java.","javax.","android.","androidx.")):raise ValueError(HOLD)
  graph[fq]=(p,body,clean,hits)
  simple.setdefault(cls[0],[]).append(fq)
 if len(roots)!=1:return None
 return graph,simple
def inspect(sources):
 parsed=parse_sources(sources)
 if parsed is None:return None
 graph,simple=parsed;missing=[]
 for fq,(p,body,clean,hits) in graph.items():
  for m in hits:
   value=m[1]
   if value in graph or value.startswith(("java.","javax.","android.")):continue
   missing.append((fq,p,m))
 if not missing:return None
 old=missing[0][2][1];name=old.rsplit(".",1)[1]
 if any(m[1]!=old for _,_,m in missing) or not 2<=len(missing)<=3 or len(simple.get(name,[]))!=1:raise ValueError(HOLD)
 new=simple[name][0];target=graph[new][0];edits={}
 common=".".join(old.split(".")[:2])+"."
 if len(old.split("."))<4 or len(new.split("."))<4 or not new.startswith(common):raise ValueError(HOLD)
 for fq,p,m in missing:
  _,body,clean,hits=graph[fq]
  if not fq.startswith(common) or p in edits or fq.rsplit(".",1)[0]==new.rsplit(".",1)[0] or body[m.start(1):m.end(1)]!=old:raise ValueError(HOLD)
  tail=clean[m.end():]
  if not re.search(r"\b"+re.escape(name)+r"\b",tail) or old in body[:m.start(1)]+body[m.end(1):]:raise ValueError(HOLD)
  edits[p]=body[:m.start(1)]+new+body[m.end(1):]
 if any(old in body for p,body in sources.items() if p not in edits):raise ValueError(HOLD)
 if sum(len(sources[p].encode()) for p in edits)>4000:raise ValueError(HOLD)
 # Verify complete graph after substitution, not just individual snippets.
 repaired={**sources,**edits};checked=parse_sources(repaired)
 if checked is None:raise ValueError(HOLD)
 for fq,(_,body,clean,hits) in checked[0].items():
  if any(m[1] not in graph and not m[1].startswith(("java.","javax.","android.")) for m in hits):raise ValueError(HOLD)
 return old,new,target,dict(sorted(edits.items()))
def compile_copy(sources,tc=None,diagnostics=None):
 # Compile source copies only. Never invoke project build scripts or Java bytecode.
 from docx_program069 import toolchain
 tc=toolchain() if tc is None else tc
 if not tc:return None
 env={k:v for k,v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS","JDK_JAVA_OPTIONS","JDK_JAVAC_OPTIONS","_JAVA_OPTIONS","CLASSPATH")}
 with tempfile.TemporaryDirectory(prefix="bob-javagraph069-") as n:
  root=Path(n);out=root/"out";out.mkdir();empty=root/"empty";empty.mkdir();paths=[]
  for p,s in sorted(sources.items()):
   if not p.endswith(".java"):continue
   # Graph parser has already validated canonical ASCII package/class paths.
   q=root/"src"/p;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(s.encode());paths.append(q)
  # Explicit bounded heap, no user annotation processors, no implicit source search,
  # no project classpath or user-supplied arguments. Compiler only, no execution.
  # Prefer the actual compiler executable when present (including JDK 8 on
  # Windows). A stripped JDK may expose only the module launcher; use that
  # only as a fallback. Startup failures are NOT "failed source tests".
  java=Path(tc["java"]);javac=java.with_name("javac.exe" if java.suffix.lower()==".exe" else "javac")
  if javac.is_file():cmd=[str(javac),"-J-Xmx256m"];mode="javac"
  else:cmd=[str(java),"-Xmx256m","-m","jdk.compiler/com.sun.tools.javac.Main"];mode="module"
  cmd += ["-proc:none","-implicit:none","-XDrawDiagnostics","-Xmaxerrs","20","-source","8","-target","8","-encoding","UTF-8","-sourcepath",str(empty),"-classpath",str(tc["android"]),"-d",str(out),*map(str,paths)]
  try:r=subprocess.run(cmd,cwd=root,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=20)
  except (OSError,subprocess.SubprocessError) as e:
   if diagnostics is not None:diagnostics.append({"mode":mode,"launch_error":type(e).__name__})
   raise ValueError(HOLD) from e
  if len(r.stderr)>100000:raise ValueError(HOLD)
  # QA callers may request stderr on synthetic fixtures only. Normal chat
  # never supplies diagnostics, and no user source is logged/transmitted.
  stderr=r.stderr.decode("utf8",errors="replace")
  if diagnostics is not None:diagnostics.append({"mode":mode,"returncode":r.returncode,"stderr":stderr})
  if r.returncode==0:return True
  # -XDrawDiagnostics reports actual source failures as filename:line:column
  # with a stable compiler.err code. JVM launch errors, invalid arguments,
  # unavailable compiler and internal exceptions must be held instead.
  if r.returncode==1 and re.search(r"(?m)^[^\r\n]*\.java:\d+:\d+:\s+compiler\.err\.",stderr):return False
  raise ValueError(HOLD)

def facts(chat):
 w=chat.s.w;project=chat.project_key();paths,limit=inventory(w)
 if not any(p.endswith(".java") for p in paths):return None if not limit else (project,{},True)
 if limit or any(p.lower().endswith((".jar",".aar",".class")) for p in paths):return project,{},True
 raw={p:read_bytes(w,p) for p in paths}
 if sum(map(len,raw.values()))>1_000_000:return project,{},True
 sources={p:b.decode("utf8") for p,b in raw.items()}
 if chat.project_key()!=project or inventory(w)!=(paths,limit) or any(read_bytes(w,p)!=b for p,b in raw.items()):raise RuntimeError(STALE)
 return project,sources,False
def mark(project,goal,sources,edits,compiled):
 return {"project":project,"goal":goal,"sources":{p:digest(s) for p,s in sorted(sources.items())},"after":{p:digest(edits.get(p,s)) for p,s in sorted(sources.items())},"compiled":compiled}
def scan(chat,goal,compiler=False):
 f=facts(chat)
 if f is None:return None
 project,sources,lim=f
 if lim:return HOLD,None,None
 try:r=inspect(sources)
 except (ValueError,OSError,TypeError,KeyError):return HOLD,None,None
 if r is None:return None
 old,new,target,edits=r
 compiled=None
 if compiler:
  before=compile_copy(sources)
  if before is not None:
   if before or any(compile_copy({**sources,p:v}) is not False for p,v in edits.items()) or compile_copy({**sources,**edits}) is not True:return HOLD,None,None
   compiled=True
  else:compiled=False
 if facts(chat)!=f:raise RuntimeError(STALE)
 answer=f"W {len(edits)} plikach Java znalazłem to samo nieaktualne odwołanie {old}. Jedyna lokalna klasa o tej nazwie to {new} w {safe_label(target)}. Wszystkie odwołania wymagają wspólnej poprawki. "
 answer+=("Kompilacja kopii: przed i po każdej pojedynczej zmianie błąd, po całej grupie sukces. Nie uruchamiałem kodu." if compiled else "Graf lokalnych importów po zmianie jest spójny. Nie potwierdziłem kompilacji ani działania programu.")
 return answer,edits,mark(project,goal,sources,edits,compiled)
def guard(chat,edits,m):
 import negative_lesson065 as n
 for p,v in edits.items():
  if n.blocked(chat,m["project"],p,read_bytes(chat.s.w,p).decode("utf8"),v):raise ValueError(n.BLOCK)
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 key=None;w=chat.s.w
 try:
  r=scan(chat,goal,True)
  if r is None:return None
  answer,edits,m=r
  if not edits or not authority(goal,"diagnosis"):return answer+" Nie zapisałem plików."
  guard(chat,edits,m)
  rows=w.group_snapshot(list(edits))
  if any(x["old"]!=m["sources"][x["path"]] for x in rows):raise RuntimeError(STALE)
  key=w.propose_group(rows,edits)["proposal"]
  for row in w.groups[key]:row["java_import_group069"]=m
  verify(chat,w.groups[key])
  return answer+" Przygotowałem jedną grupę zmian do zatwierdzenia. Oryginały bez zmian."
 except RuntimeError:
  if key:w.groups.pop(key,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError):
  if key:w.groups.pop(key,None)
  return HOLD
def verify(chat,rows):
 if not any(r.get("java_import_group069") for r in rows):return
 m=rows[0].get("java_import_group069")
 if not m or any(r.get("java_import_group069")!=m for r in rows):raise ValueError(STALE)
 r=scan(chat,m["goal"])
 if r is None or r[2] is None:raise ValueError(STALE)
 _,edits,current=r;current["compiled"]=m["compiled"]
 if current!=m or edits!={r["path"]:r["new_text"] for r in rows}:raise ValueError(STALE)
 guard(chat,edits,m)
def verify_applied(chat,rows):
 m=rows[0]["java_import_group069"];f=facts(chat)
 if f is None or f[2] or f[0]!=m["project"] or {p:digest(s) for p,s in f[1].items()}!=m["after"]:raise ValueError(STALE)
 if m["compiled"] and compile_copy(f[1]) is not True:raise ValueError(STALE)
 if facts(chat)!=f:raise ValueError(STALE)
 return " Po zapisie ponownie potwierdziłem wszystkie pliki i kompilację kopii." if m["compiled"] else " Po zapisie potwierdziłem wszystkie pliki i graf importów; kompilacja niepotwierdzona."
