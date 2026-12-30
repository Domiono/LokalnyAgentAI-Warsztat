"""Read-only bounded dependency manifest diagnostics; never installs or executes."""
import re,json
from json_format052 import validate
from project_audit052 import read_bytes
from project_read import scrub
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+zależności\s+w\s+pliku\s+([A-Za-z0-9_./-]{0,130}(?:requirements\.txt|package\.json))[?!]?",text.strip())
 if not m:m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+zaleznosci\s+w\s+pliku\s+([A-Za-z0-9_./-]{0,130}(?:requirements\.txt|package\.json))[?!]?",text.strip())
 return m.group(1) if m and m.group(1).split("/")[-1] in ("requirements.txt","package.json") else None
PY_NAME=r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}"
PY_SPEC=re.compile(rf"({PY_NAME})(?:\[[A-Za-z0-9_,.-]{{1,60}}\])?\s*((?:==|~=|>=|<=|!=|>|<)\s*[A-Za-z0-9][A-Za-z0-9.*+!-]{{0,79}})?")
NPM_NAME=re.compile(r"(?:@[a-z0-9][a-z0-9._-]{0,39}/)?[a-z0-9][a-z0-9._-]{0,79}")
NPM_VERSION=re.compile(r"[0-9a-zA-Z.*+~^<>=| -]{1,80}")
SEMVER=re.compile(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?(?:\+[A-Za-z0-9.-]+)?")
PROTECTED=re.compile(r"(?i)secret|credential|password|token|private.key")
def visible(name):
 return not PROTECTED.search(name) and scrub(name)==name
def req_report(source):
 rows=[];seen=set();pinned=range_count=bare=unknown=duplicates=0
 for line in source.lstrip("\ufeff").splitlines():
  line=line.strip()
  if not line or line.startswith("#"):continue
  # Only simple names and one version operator; no includes, URLs, extras commands or markers.
  m=PY_SPEC.fullmatch(line)
  if not m or not visible(m[1]):unknown+=1;continue
  name=m[1];norm=re.sub(r"[-_.]+","-",name.lower());spec=(m[2] or "").replace(" ","")
  if norm in seen:duplicates+=1;continue
  seen.add(norm)
  exact=spec.startswith("==") and "*" not in spec
  if exact:pinned+=1
  elif spec:range_count+=1
  else:bare+=1
  if len(rows)<12:rows.append(f"• {name}{spec}" if spec else f"• {name} (bez wersji)")
 result=f"requirements.txt: unikalne rozpoznane zależności {len(seen)}; dokładne wersje {pinned}; zakresy {range_count}; bez wersji {bare}; powtórzenia {duplicates}; nierozpoznane {unknown}."
 return result+("\n"+"\n".join(rows) if rows else "")+("\nLista skrócona do 12." if len(seen)>12 else "")+"\nNie instalowałem pakietów, nie sprawdzałem dostępności ani rzeczywistych importów. Adresy, opcje i złożone deklaracje pominięto."
def npm_report(source):
 validate(source);doc=json.loads(source)
 if not isinstance(doc,dict):raise ValueError("Brak obiektu.")
 rows=[];seen=set();pinned=range_count=unknown=duplicates=0
 for section in ("dependencies","devDependencies","optionalDependencies","peerDependencies"):
  values=doc.get(section,{})
  if not isinstance(values,dict):unknown+=1;continue
  for name,version in sorted(values.items()):
   if not NPM_NAME.fullmatch(name) or not visible(name) or not isinstance(version,str) or not NPM_VERSION.fullmatch(version) or not version.strip() or not (SEMVER.fullmatch(version) or re.fullmatch(r"[0-9.*~^<>=| +\-]+|(?:latest|next)",version)):unknown+=1;continue
   if name in seen:duplicates+=1;continue
   seen.add(name)
   if SEMVER.fullmatch(version):pinned+=1
   else:range_count+=1
   if len(rows)<12:rows.append(f"• {name} {version} ({section})")
 scripts=doc.get("scripts")
 result=f"package.json: unikalne rozpoznane zależności {len(seen)}; dokładne wersje {pinned}; zakresy lub tagi {range_count}; powtórzenia między sekcjami {duplicates}; nierozpoznane {unknown}; deklaracje skryptów {len(scripts) if isinstance(scripts,dict) else 0}."
 return result+("\n"+"\n".join(rows) if rows else "")+("\nLista skrócona do 12." if len(seen)>12 else "")+"\nNie wykonywałem skryptów ani instalacji; adresy i złożone deklaracje pominięto. Nie sprawdzałem rejestru pakietów."
def run(w,path):
 raw=read_bytes(w,path);source=raw.decode("utf-8-sig")
 return npm_report(source) if path.endswith("/package.json") or path=="package.json" else req_report(source)
