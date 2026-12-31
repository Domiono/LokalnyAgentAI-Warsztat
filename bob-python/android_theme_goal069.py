"""Static Android resource-link diagnosis, one manifest theme literal only."""
import re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from coding_goal_host068 import authority
from natural_chat import fold
from program_adapters import scan,safe_path
from godot_signal_repair066 import distance
from project_audit052 import safe_label
from example_memory059 import digest
STALE="Manifest, zasoby lub zakres projektu Android zmieniły się podczas kontroli. Ponów diagnozę."
HOLD="Nie potwierdziłem jednej bezpiecznej poprawki zasobu motywu Android. Zależności, warianty lub nazwy są niejednoznaczne. Nie zmieniam plików."
MANIFESTS={"AndroidManifest.xml","app/src/main/AndroidManifest.xml","src/main/AndroidManifest.xml"}
ANDROID="{http://schemas.android.com/apk/res/android}"
STYLE=r"[A-Za-z][A-Za-z0-9_.]{4,80}"
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:apk|android|manifest)\b",t) and re.search(r"\b(?:nie chce sie zbudowac|nie buduje sie|nie kompiluje sie|blad kompilacji|blad budowania|nie moge zbudowac|nie dziala kompilacja)\b",t) and re.search(r"\b(?:napraw\w*|popraw\w*|ogarnij|sprawdz\w*|znajdz przyczyn\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def path_ok(path):return path in MANIFESTS
def relevant(path):
 return path.endswith("/AndroidManifest.xml") or path=="AndroidManifest.xml" or path.endswith((".gradle",".gradle.kts",".aar")) or bool(re.search(r"(?:^|/)res/values[^/]*/[^/]+\.xml$",path))
def inventory(w):
 paths,limit=scan(w.root,1000)
 return sorted(p for p in paths if relevant(p) and not any(x in ("build","out","node_modules") for x in p.split("/"))),limit
def read_bytes(w,path):
 p=safe_path(w.root,path)
 if p.stat().st_size>80000:raise ValueError(HOLD)
 with p.open("rb") as f:b=f.read(80001)
 if len(b)>80000 or b"-----BEGIN " in b and b"PRIVATE KEY-----" in b:raise ValueError(HOLD)
 return b
def xml(body):
 if len(body)>80000 or "<!" in body or "\0" in body:raise ValueError(HOLD)
 try:return ET.fromstring(body)
 except ET.ParseError as e:raise ValueError(HOLD) from e
def gradle_ok(paths,sources,manifest):
 # The proof deliberately excludes arbitrary Gradle scripts, dependencies,
 # overlays, sourceSets, flavors, libraries and composite builds.
 scripts={p for p in paths if p.endswith((".gradle",".gradle.kts"))}
 if any(p.endswith(".aar") for p in paths):return False
 if manifest=="AndroidManifest.xml":return not scripts
 build="app/build.gradle" if manifest.startswith("app/") else "build.gradle"
 settings="settings.gradle"
 if scripts!={build,settings}:return False
 setting=" ".join(sources[settings].split())
 if manifest.startswith("app/"):
  if not re.fullmatch(r"(?:(?:rootProject\.name\s*=\s*['\"][A-Za-z0-9_ -]{1,60}['\"])\s*;?\s*)?include\s*(?:\(\s*)?['\"]:app['\"]\s*\)?\s*;?",setting):return False
 elif not re.fullmatch(r"rootProject\.name\s*=\s*['\"][A-Za-z0-9_ -]{1,60}['\"]\s*;?",setting):return False
 body=" ".join(sources[build].split())
 p=r"plugins\s*\{\s*id\s*['\"]com\.android\.application['\"](?:\s*version\s*['\"][0-9.]{3,15}['\"])?\s*;?\s*\}\s*android\s*\{\s*namespace\s*['\"][A-Za-z][A-Za-z0-9_.]{2,100}['\"]\s*;?\s*compileSdk\s+\d{2}\s*;?\s*defaultConfig\s*\{\s*(?:(?:applicationId\s*['\"][A-Za-z][A-Za-z0-9_.]{2,100}['\"]|minSdk\s+\d{2}|targetSdk\s+\d{2}|versionCode\s+\d{1,8}|versionName\s*['\"][0-9.]{1,15}['\"])\s*;?\s*){1,5}\}\s*\}\s*(?:dependencies\s*\{\s*\})?"
 return re.fullmatch(p,body) is not None
def inspect(paths,sources):
 manifests=[p for p in paths if p=="AndroidManifest.xml" or p.endswith("/AndroidManifest.xml")]
 if not manifests:return None
 if len(manifests)!=1 or manifests[0] not in MANIFESTS:return HOLD,None,None
 path=manifests[0];prefix=path[:-len("AndroidManifest.xml")];body=sources[path]
 root=xml(body)
 apps=root.findall("application")
 if root.tag!="manifest" or len(apps)!=1 or "http://schemas.android.com/tools" in body:return HOLD,None,None
 theme=apps[0].get(ANDROID+"theme")
 if not theme or not theme.startswith("@style/"):return None
 old=theme[7:]
 if not re.fullmatch(STYLE,old) or not gradle_ok(paths,sources,path):return HOLD,None,None
 if any(n is not apps[0] and n.get(ANDROID+"theme") is not None for n in root.iter()):return HOLD,None,None
 values=[p for p in paths if re.search(r"(?:^|/)res/values[^/]*/[^/]+\.xml$",p)]
 if not values or any(not re.fullmatch(re.escape(prefix)+r"res/values/[A-Za-z0-9_]+\.xml",p) for p in values):return HOLD,None,None
 styles={}
 for p in values:
  rr=xml(sources[p])
  if rr.tag!="resources":return HOLD,None,None
  for n in rr:
   if n.tag in ("item","public") and n.get("type")=="style":return HOLD,None,None
   if n.tag=="style":
    name=n.get("name")
    if not isinstance(name,str) or not re.fullmatch(STYLE,name) or name in styles:return HOLD,None,None
    styles[name]=p
 if old in styles:return None
 matches=[name for name in styles if 1<=distance(old,name)<=2]
 if len(matches)!=1:return HOLD,None,None
 name=matches[0]
 # Require exactly one actual lexical android:theme attribute. No XML
 # serialization, comments, DTD, other reference replacement or newline changes.
 pat=re.compile(r'(android:theme\s*=\s*["\'])@style/'+re.escape(old)+r'(["\'])')
 hits=list(pat.finditer(body))
 if len(hits)!=1 or hits[0][1][-1]!=hits[0][2]:return HOLD,None,None
 candidate=pat.sub(lambda m:m[1]+"@style/"+name+m[2],body,count=1)
 check=xml(candidate)
 if check.find("application").get(ANDROID+"theme")!="@style/"+name:return HOLD,None,None
 return f"W {safe_label(path)} motyw aplikacji wskazuje nieistniejący zasób {old}. Jedyny podobny lokalny styl to {name} w {safe_label(styles[name])}. Proponuję zmienić tylko odwołanie motywu. Nie uruchamiałem Gradle ani projektu; to kontrola statyczna lokalnych deklaracji.",path,candidate
def scan_goal(chat,text):
 w=chat.s.w;project=chat.project_key();paths,limit=inventory(w)
 if not any(path in MANIFESTS for path in paths):return None
 if limit or len(paths)>60:return HOLD,None,None,None
 try:
  if any(p.endswith(".aar") for p in paths):return HOLD,None,None,None
  raws={p:read_bytes(w,p) for p in paths}
  if sum(map(len,raws.values()))>2_000_000:return HOLD,None,None,None
  sources={p:b.decode("utf-8") for p,b in raws.items()}
  for value in sources.values():
   if "-----BEGIN " in value or "\0" in value:raise ValueError(HOLD)
  r=inspect(paths,sources)
  if r is None:return None
  message,path,candidate=r
  if candidate is None:return message,None,None,None
  if chat.project_key()!=project or inventory(w)!=(paths,limit) or any(read_bytes(w,p)!=b for p,b in raws.items()):raise RuntimeError(STALE)
  return message,path,candidate,{"project":project,"task":text,"files":{p:digest(b.decode("utf-8")) for p,b in raws.items()},"path":path,"new":digest(candidate)}
 except (OSError,ValueError,TypeError,KeyError,UnicodeError):return HOLD,None,None,None
def handle(chat,text):
 if not request(text) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None;found=None
 try:
  found=scan_goal(chat,text)
  if found is None:return None
  answer,p,new,marker=found
  if new is None:return answer
  if not authority(text,"diagnosis"):return answer+" Tylko sprawdziłem; nie zapisałem pliku."
  old=read_bytes(w,p).decode("utf-8")
  k=w.propose_android_manifest(p,new,marker,old)["proposal"]
  if scan_goal(chat,text)!=found:raise RuntimeError(STALE)
  return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (OSError,ValueError,TypeError,KeyError,UnicodeError):
  if k:w.pending.pop(k,None)
  return HOLD if found else None
def verify(chat,row):
 m=row.get("android_theme069")
 if m is None:return
 try:r=scan_goal(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
