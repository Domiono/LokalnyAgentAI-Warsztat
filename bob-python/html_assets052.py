"""Read-only local resource references from HTML; never fetch URLs or run scripts."""
import re
from html.parser import HTMLParser
from pathlib import PurePosixPath
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:zasoby|odwołania|odwolania)\s+html\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.html)[?!]?",text.strip())
 return m[1] if m else None
class Parser(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.refs=[];self.limited=False
 def handle_starttag(self,tag,attrs):
  if len(self.refs)>=60:self.limited=True;return
  a=dict(attrs)
  key='href' if tag=='link' and 'stylesheet' in (a.get('rel') or '').lower().split() else 'src' if tag in ('img','script') else None
  if key and isinstance(a.get(key),str):self.refs.append((tag,a[key]))
def classify(path,ref,exists):
 v=ref.strip()
 if re.match(r"(?i)^(?:https?:)?//",v):return "zewnętrzny",None
 if v.lower().startswith("data:"):return "osadzony",None
 if not v or v.startswith(("/", "#")) or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:",v):return "niepotwierdzony",None
 # Deliberately do not decode ambiguous percent encodings, paths outside scope, or absolute URLs.
 clean=re.split(r"[?#]",v,1)[0]
 if clean.startswith("./"):clean=clean[2:]
 if not clean or not re.fullmatch(r"[A-Za-z0-9_. /-]{1,240}",clean) or any(x in (".","..","") for x in clean.split("/")):return "niepotwierdzony",None
 p=str(PurePosixPath(path).parent / clean)
 try:return ("istnieje" if exists(p) else "brak"),p
 except (ValueError,OSError):return "niepotwierdzony",None
def report(source,path,exists):
 p=Parser();p.feed(source);p.close();counts={x:0 for x in ("istnieje","brak","zewnętrzny","osadzony","niepotwierdzony")};rows=[]
 for tag,ref in p.refs:
  state,local=classify(path,ref,exists);counts[state]+=1
  if local and len(rows)<12:rows.append(f"• {tag}: {local} — {state}")
 out=f"Zasoby HTML: {len(p.refs)}; lokalne istniejące {counts['istnieje']}; brak {counts['brak']}; zewnętrzne {counts['zewnętrzny']}; osadzone {counts['osadzony']}; niepotwierdzone {counts['niepotwierdzony']}."
 return out+("\n"+"\n".join(rows) if rows else "")+("\nKontrola ograniczona." if p.limited or counts['istnieje']+counts['brak']>12 else "")+"\nSprawdziłem tylko literały src/href obrazów, skryptów i stylów. Nie otwierałem internetu, nie uruchamiałem HTML ani nie zapisałem zmian."
def run(w,path):return report(w.read(path),path,lambda p:safe_path(w.root,p,must_exist=False).is_file())
