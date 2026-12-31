"""Static source↔layout resource-ID proof. No user's Java/Gradle execution."""
import re
from natural_chat import fold
from coding_goal_host068 import authority
from program_adapters import scan
from android_theme_goal069 import MANIFESTS,ANDROID,xml,gradle_ok,relevant as theme_relevant,read_bytes
from godot_signal_repair066 import distance
from project_audit052 import safe_label
from example_memory059 import digest
STALE="Kod, układ lub zakres zasobów Android zmienił się podczas kontroli. Ponów diagnozę."
HOLD="Nie potwierdziłem jednego brakującego identyfikatora widoku Android. Zasoby, zależności lub powiązanie układu są niejednoznaczne. Niczego nie zmieniłem."
ID=r"[a-z][a-z0-9_]{3,70}"
PACKAGE=r"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)+"
CALL=re.compile(r"(?m)^[ \t]*(?:final[ \t]+)?([A-Za-z][A-Za-z0-9_]*)[ \t]+[A-Za-z][A-Za-z0-9_]*[ \t]*=[ \t]*(?:\([ \t]*([A-Za-z][A-Za-z0-9_]*)[ \t]*\)[ \t]*)?findViewById\(\s*R\.id\.("+ID+r")\s*\)\s*;")
def request(text):
 if not isinstance(text,str) or len(text)>300 or authority(text,"diagnosis") is None:return False
 t=fold(text)
 return bool(re.search(r"\b(?:apk|android)\b",t) and re.search(r"\b(?:przycisk\w*|pole|pola|widok\w*|uklad\w*|ekran\w*|element\w*|identyfikator\w*|r\.id)\b",t) and re.search(r"\b(?:nie chce sie zbudowac|nie buduje sie|nie kompiluje sie|blad kompilacji|blad budowania|nie moge zbudowac|nie dziala kompilacja)\b",t) and re.search(r"\b(?:napraw\w*|popraw\w*|ogarnij|sprawdz\w*|znajdz przyczyn\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def relevant(p):
 return theme_relevant(p) or p.endswith(".java") or bool(re.search(r"(?:^|/)res/[^/]+/[^/]+\.xml$",p))
def inventory(w):
 paths,limit=scan(w.root,1000)
 return sorted(p for p in paths if relevant(p) and not any(x in ("build","out","node_modules") for x in p.split("/"))),limit
def lexical(s):
 # Conservative Java subset; mask comments and literals without changing spans.
 # Unclosed comments/literals and Unicode escape lexing are held.
 if re.search(r"\\u+[0-9a-fA-F]{4}",s) or '"""' in s or '\0' in s:raise ValueError(HOLD)
 pattern=re.compile(r'/\*.*?\*/|//[^\r\n]*|"(?:\\.|[^"\\\r\n])*"|\'(?:\\.|[^\'\\\r\n])*\'',re.S)
 def blank(m):return "".join(c if c in "\r\n" else " " for c in m[0])
 clean=pattern.sub(blank,s)
 if re.search(r'/\*|["\']',clean):raise ValueError(HOLD)
 return clean
def inspect(paths,sources):
 manifests=[p for p in paths if p=="AndroidManifest.xml" or p.endswith("/AndroidManifest.xml")]
 if not manifests:return None
 if len(manifests)!=1 or manifests[0] not in MANIFESTS:return HOLD,None,None
 manifest=manifests[0];prefix=manifest[:-len("AndroidManifest.xml")];body=sources[manifest]
 root=xml(body);apps=root.findall("application")
 if root.tag!="manifest" or len(apps)!=1 or "http://schemas.android.com/tools" in body or not gradle_ok(paths,sources,manifest):return HOLD,None,None
 pkg=root.get("package")
 if not isinstance(pkg,str) or not re.fullmatch(PACKAGE,pkg):return HOLD,None,None
 if manifest!="AndroidManifest.xml":
  build="app/build.gradle" if manifest.startswith("app/") else "build.gradle"
  matches=re.findall(r"\bnamespace\s*['\"]("+PACKAGE+r")['\"]",sources[build])
  if matches!=[pkg]:return HOLD,None,None
 apps=apps[0];acts=apps.findall("activity")
 if len(acts)!=1 or apps.findall("activity-alias"):return HOLD,None,None
 name=acts[0].get(ANDROID+"name","")
 cls=pkg+name if name.startswith(".") else name if "." in name else pkg+"."+name
 if not re.fullmatch(PACKAGE,cls) or not cls.startswith(pkg+"."):return HOLD,None,None
 java=[p for p in paths if p.endswith(".java")]
 # This proof owns one app Activity and no other user-defined R class,
 # source variants or dynamic resource helpers.
 expected=(prefix+"java/" if manifest!="AndroidManifest.xml" else "src/")+cls.replace(".","/")+".java"
 if java!=[expected]:return HOLD,None,None
 layout_files=[p for p in paths if re.search(r"(?:^|/)res/layout[^/]*/[^/]+\.xml$",p)]
 xmls=[p for p in paths if re.search(r"(?:^|/)res/[^/]+/[^/]+\.xml$",p)]
 if not layout_files:return None
 if any(not re.fullmatch(re.escape(prefix)+r"res/(?:layout|values|drawable|color|menu|xml|anim|animator|mipmap)/[A-Za-z0-9_]+\.xml",p) for p in xmls):return HOLD,None,None
 source=sources[expected];clean=lexical(source)
 if re.findall(r"\bpackage\s+("+PACKAGE+r")\s*;",clean)!=[pkg] or re.search(r"\b(?:getIdentifier|class\s+R|import\s+[^;]+\.R\s*;|import\s+[^;]+\.\*\s*;|import\s+static\b)",clean):return HOLD,None,None
 if len(re.findall(r"\bclass\s+"+re.escape(cls.rsplit(".",1)[-1])+r"\s+extends\s+Activity\b",clean))!=1 or len(re.findall(r"\bclass\s+",clean))!=1:return HOLD,None,None
 layouts=re.findall(r"\bsetContentView\(\s*R\.layout\.([a-z][a-z0-9_]{0,70})\s*\)",clean)
 if len(layouts)!=1 or len(re.findall(r"\bsetContentView\s*\(",clean))!=1:return HOLD,None,None
 layout=prefix+"res/layout/"+layouts[0]+".xml"
 if layout not in layout_files:return HOLD,None,None
 allids=set();local={}
 for p in xmls:
  r=xml(sources[p])
  if "http://schemas.android.com/tools" in sources[p]:return HOLD,None,None
  for node in r.iter():
   if node.tag in ("include","merge","ViewStub","android.view.ViewStub"):return HOLD,None,None
   for attr,val in node.attrib.items():
    if val.startswith("@+id/"):
     value=val[5:]
     if not re.fullmatch(r"[a-z][a-z0-9_]{0,70}",value):return HOLD,None,None
     allids.add(value)
     if p==layout:
      if attr!=ANDROID+"id" or value in local:return HOLD,None,None
      local[value]=node.tag
   text=(node.text or "").strip()
   if "@+id/" in text:
    if not re.fullmatch(r"@\+id/[a-z][a-z0-9_]{0,70}",text):return HOLD,None,None
    allids.add(text[5:])
   if node.tag in ("item","public") and node.get("type")=="id":
    value=node.get("name")
    if not isinstance(value,str):return HOLD,None,None
    allids.add(value)
 ids=list(re.finditer(r"\bR\.id\.([a-z][a-z0-9_]{0,70})\b",clean))
 missing=[m for m in ids if m[1] not in allids]
 if not missing:return None
 if len(missing)!=1:return HOLD,None,None
 hit=missing[0];old=hit[1];calls=[m for m in CALL.finditer(clean) if m.start(3)==hit.start(1)]
 if len(calls)!=1:return HOLD,None,None
 call=calls[0];typ=call[1]
 if call[2] and call[2]!=typ:return HOLD,None,None
 if not re.search(r"\bimport\s+android\.widget\."+re.escape(typ)+r"\s*;",clean):return HOLD,None,None
 matches=[n for n,tag in local.items() if tag in (typ,"android.widget."+typ) and 1<=distance(old,n)<=2]
 if len(matches)!=1:return HOLD,None,None
 new=matches[0]
 if source[hit.start(1):hit.end(1)]!=old:return HOLD,None,None
 candidate=source[:hit.start(1)]+new+source[hit.end(1):]
 if re.search(r"\bR\.id\."+re.escape(old)+r"\b",lexical(candidate)):return HOLD,None,None
 return f"W {safe_label(expected)} kod odwołuje się do nieistniejącego identyfikatora widoku {old}. Układ {safe_label(layout)} rzeczywiście zawiera pasujący widok {typ} o nazwie {new}. Proponuję zmienić tylko jeden identyfikator w kodzie Java; nie zmieniam układu ani Gradle. Kontrola statyczna lokalnych deklaracji, nie uruchamiałem projektu.",expected,candidate
def scan_goal(chat,text):
 w=chat.s.w;project=chat.project_key();paths,limit=inventory(w)
 if not any(p in MANIFESTS for p in paths):return None
 if limit or len(paths)>60 or any(p.endswith(".aar") for p in paths):return HOLD,None,None,None
 try:
  raw={p:read_bytes(w,p) for p in paths}
  if sum(map(len,raw.values()))>2_000_000:return HOLD,None,None,None
  sources={p:b.decode("utf-8") for p,b in raw.items()}
  if any("-----BEGIN " in s or "\0" in s for s in sources.values()):return HOLD,None,None,None
  r=inspect(paths,sources)
  if r is None:return None
  answer,p,new=r
  if new is None:return answer,None,None,None
  if project!=chat.project_key() or inventory(w)!=(paths,limit) or any(read_bytes(w,p)!=b for p,b in raw.items()):raise RuntimeError(STALE)
  return answer,p,new,{"project":project,"task":text,"files":{p:digest(s) for p,s in sources.items()},"path":p,"new":digest(new)}
 except (OSError,ValueError,TypeError,KeyError,UnicodeError):return HOLD,None,None,None
def handle(chat,text):
 if not request(text) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None;found=None
 try:
  found=scan_goal(chat,text)
  if found is None:return None
  answer,p,new,m=found
  if new is None:return answer
  if not authority(text,"diagnosis"):return answer+" Tylko sprawdziłem; nie zapisałem pliku."
  old=read_bytes(w,p).decode("utf-8")
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan_goal(chat,text)!=found:raise RuntimeError(STALE)
  w.pending[k].update(android_id069=m,exact_old=digest(old))
  return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (OSError,ValueError,TypeError,KeyError,UnicodeError):
  if k:w.pending.pop(k,None)
  return HOLD if found else None
def verify(chat,row):
 m=row.get("android_id069")
 if m is None:return
 try:r=scan_goal(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
