"""Static proof of one missing internal Android Activity declaration."""
import re
from natural_chat import fold
from cwd_path_goal069 import allowed
from android_theme_goal069 import MANIFESTS,ANDROID,xml,gradle_ok,read_bytes
from android_id_goal069 import lexical,PACKAGE
from program_adapters import scan
from project_audit052 import safe_label
from example_memory059 import digest
STALE="Manifest, kod ekranów lub zakres projektu Android zmienił się podczas kontroli. Ponów diagnozę."
HOLD="Nie potwierdziłem jednego brakującego wewnętrznego ekranu Android w manifeście. Niczego nie zmieniłem."
ID=r"[A-Za-z][A-Za-z0-9_]{0,63}"
CALL=re.compile(r"(?<![.\w])startActivity\s*\(\s*new\s+Intent\s*\(\s*(?:(("+ID+r")\s*\.\s*)?this)\s*,\s*("+ID+r")\s*\.\s*class\s*\)\s*\)\s*;")
def request(goal):
 if not isinstance(goal,str) or len(goal)>300 or allowed(goal) is None:return False
 t=fold(goal)
 return bool(re.search(r"\b(?:apk|android|activity)\b",t) and re.search(r"\b(?:ekran\w*|stron\w*|okn\w*|activity|widok\w*)\b",t) and re.search(r"\b(?:otwiera\w*|przejsc\w*|przelacz\w*|klik\w*|activitynotfoundexception)\b",t) and re.search(r"\b(?:nie|blad\w*|zamyka\w*|awari\w*|crash\w*|activitynotfoundexception)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def relevant(p):
 return p=="AndroidManifest.xml" or p.endswith("/AndroidManifest.xml") or p.endswith((".java",".kt",".class",".jar",".aar",".gradle",".gradle.kts"))
def inventory(w):
 paths,limit=scan(w.root,1000)
 return sorted(p for p in paths if relevant(p) and not any(x in ("build","out","node_modules") for x in p.split("/"))),limit
def classname(name,pkg):
 return pkg+name if name.startswith(".") else name if "." in name else pkg+"."+name
def class_fact(path,body,root,pkg):
 clean=lexical(body)
 names=re.findall(r"\bpackage\s+("+PACKAGE+r")\s*;",clean)
 if len(names)!=1:return None
 namespace=names[0]
 declared=re.findall(r"\b(?:class|interface|enum|record)\s+("+ID+r")\b",clean)
 if len(declared)!=1:return None
 name=declared[0];fqn=namespace+"."+name
 if path!=root+fqn.replace(".","/")+".java":return None
 imports=re.findall(r"\bimport\s+([^;]+);",clean)
 if any(not re.fullmatch(PACKAGE,x.strip()) for x in imports) or len({x.strip().rsplit(".",1)[-1] for x in imports})!=len(imports):return None
 plain=bool(re.search(r"\bpublic\s+(?:final\s+)?class\s+"+re.escape(name)+r"\s+extends\s+Activity\s*\{",clean) and len([x for x in imports if x.strip()=="android.app.Activity"])==1 and not re.search(r"\b(?:abstract|native)\b",clean) and not re.search(r"\b"+re.escape(name)+r"\s*\(",clean))
 # No source constructor; ordinary framework default public constructor.
 return {"name":name,"fqn":fqn,"package":namespace,"clean":clean,"activity":plain,"imports":[x.strip() for x in imports]}
def inspect(paths,sources):
 manifests=[p for p in paths if p=="AndroidManifest.xml" or p.endswith("/AndroidManifest.xml")]
 if not manifests:return None
 if len(manifests)!=1 or manifests[0] not in MANIFESTS or any(p.endswith((".kt",".class",".jar",".aar")) for p in paths):return None
 manifest=manifests[0];body=sources[manifest];r=xml(body);apps=r.findall("application")
 if r.tag!="manifest" or len(apps)!=1 or "http://schemas.android.com/tools" in body or r.findall("instrumentation") or not gradle_ok(paths,sources,manifest):return None
 pkg=r.get("package");app=apps[0]
 if not pkg or not re.fullmatch(PACKAGE,pkg) or app.findall("activity-alias") or app.get(ANDROID+"enabled","true")!="true" or app.get(ANDROID+"name") or app.get(ANDROID+"permission"):return None
 if manifest!="AndroidManifest.xml":
  build="app/build.gradle" if manifest.startswith("app/") else "build.gradle"
  if re.findall(r"\bnamespace\s*['\"]("+PACKAGE+r")['\"]",sources[build])!=[pkg]:return None
 prefix=manifest[:-len("AndroidManifest.xml")];root=prefix+"java/" if prefix else "src/"
 registered={}
 for n in app.findall("activity"):
  name=n.get(ANDROID+"name")
  if not name or "$" in name:return None
  fqn=classname(name,pkg)
  if not re.fullmatch(PACKAGE,fqn) or fqn in registered:return None
  registered[fqn]=n
 if not registered:return None
 facts={}
 java=[p for p in paths if p.endswith(".java")]
 if not 2<=len(java)<=30:return None
 for p in java:
  f=class_fact(p,sources[p],root,pkg)
  if f is None or f["fqn"] in facts:return None
  facts[f["fqn"]]=f
 if any(n not in facts for n in registered) or any(f["name"] in ("Activity","Intent") for f in facts.values()):return None
 missing={}
 for fqn in sorted(registered):
  f=facts[fqn];s=f["clean"]
  hits=list(CALL.finditer(s));all_calls=re.findall(r"\bstartActivity\s*\(",s)
  if not hits and not all_calls:continue
  if len(hits)!=len(all_calls) or not f["activity"] or registered[fqn].get(ANDROID+"enabled","true")!="true" or f["imports"].count("android.content.Intent")!=1 or re.search(r"\b(?:startActivityForResult|setClassName|setComponent)\s*\(",s):return None
  # An anonymous object's "this" is not this Activity; require explicit
  # qualification in that case, and hold overloaded/unknown bindings.
  anonymous=bool(re.search(r"\bnew\s+"+ID+r"\s*\([^;{}]*\)\s*\{",s))
  for hit in hits:
   qualifier,target=hit[2],hit[3]
   if qualifier and qualifier!=f["name"] or not qualifier and anonymous:return None
   dest=f["package"]+"."+target
   if any(x.rsplit(".",1)[-1]==target and x!=dest for x in f["imports"]):return None
   if dest not in facts or not facts[dest]["activity"]:return None
   if dest not in registered:missing.setdefault(dest,[]).append(fqn)
 if len(missing)!=1:return None
 target,callers=next(iter(missing.items()))
 # Exact one literal insertion; use namespace-resolved XML to verify the
 # added element, no replacement of existing exported flags or permissions.
 closes=list(re.finditer(r"(?m)^([ \t]*)</application>[ \t]*(?=\r?$)",body))
 if len(closes)!=1 or 'xmlns:android="http://schemas.android.com/apk/res/android"' not in body:return None
 close=closes[0];nl="\r\n" if "\r\n" in body else "\n"
 ins=close[1]+'    <activity android:name="'+target+'" android:exported="false" />'+nl
 new=body[:close.start()]+ins+body[close.start():];after=xml(new);new_app=after.find("application")
 added=[n for n in new_app.findall("activity") if n.get(ANDROID+"name")==target]
 if len(added)!=1 or added[0].attrib!={ANDROID+"name":target,ANDROID+"exported":"false"} or len(added[0]):return None
 # Compare structural trees after removing exact additional node.
 import xml.etree.ElementTree as ET
 new_app.remove(added[0])
 def proof(n):return (n.tag,dict(n.attrib),(n.text or "").strip(),tuple(proof(x) for x in n))
 if proof(after)!=proof(r):return None
 return manifest,new,target,callers
def scan_goal(chat,goal):
 w=chat.s.w;project=chat.project_key();paths,limit=inventory(w)
 if limit or len(paths)>60 or any(p.endswith((".kt",".class",".jar",".aar")) for p in paths):return None
 raws={p:read_bytes(w,p) for p in paths}
 if sum(map(len,raws.values()))>2_000_000:return None
 sources={p:b.decode("utf-8") for p,b in raws.items()}
 if any("-----BEGIN " in s or "\0" in s for s in sources.values()):return None
 r=inspect(paths,sources)
 if r is None:return None
 manifest,new,target,callers=r
 if chat.project_key()!=project or inventory(w)!=(paths,limit) or any(read_bytes(w,p)!=b for p,b in raws.items()):raise RuntimeError(STALE)
 m={"project":project,"goal":goal,"files":{p:digest(s) for p,s in sources.items()},"path":manifest,"new":digest(new)}
 return f"Zarejestrowany ekran {safe_label(', '.join(sorted(set(callers))))} próbuje otworzyć istniejący ekran {safe_label(target)}, którego brakuje w {safe_label(manifest)}. Dodałem w propozycji tylko deklarację wewnętrzną exported=false, bez dodatkowych filtrów i uprawnień. Kontrola statyczna kodu i manifestu, nie uruchomiłem projektu.",manifest,new,m
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan_goal(chat,goal)
  if r is None:return HOLD
  answer,p,new,m=r
  if not allowed(goal):return answer+" Nie zapisałem pliku."
  old=read_bytes(w,p).decode("utf-8")
  k=w.propose_android_activity069(p,new,m,old)["proposal"];verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("android_activity069")
 if m is None:return
 try:r=scan_goal(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
