"""Conservative literal top-level Python imports; check candidate files, no imports executed."""
import re
from pathlib import PurePosixPath
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)sprawdź\s+importy\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.py)[?!]?",text.strip()) or re.fullmatch(r"(?iu)sprawdz\s+importy\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.py)[?!]?",text.strip())
 return m[1] if m else None
MOD=r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*"
IMPORT=re.compile(r"^import\s+("+MOD+r")(?:\s+as\s+[A-Za-z_]\w*)?\s*(?:#.*)?$")
FROM=re.compile(r"^from\s+(\.*"+MOD+r")\s+import\s+(?:[A-Za-z_]\w*|\*)(?:\s+as\s+[A-Za-z_]\w*)?\s*(?:#.*)?$")
def scan(source):
 if '"""' in source or "'''" in source:return [],True
 rows=[];limited=False
 for i,line in enumerate(source.splitlines(),1):
  if i>3000 or len(rows)>=40:limited=True;break
  m=IMPORT.fullmatch(line) or FROM.fullmatch(line)
  if m:rows.append((i,m[1]))
 return rows,limited
def options(path,module):
 folder=PurePosixPath(path).parent
 if module.startswith("."):
  dots=len(module)-len(module.lstrip("."));part=module[dots:];base=folder
  for _ in range(dots-1):
   if str(base)==".":return []
   base=base.parent
  bases=[base]
 else:part=module;bases=[PurePosixPath("."),folder]
 join=part.replace(".","/")
 return list(dict.fromkeys(str(base / candidate) for base in bases for candidate in (join+".py",join+"/__init__.py")))
def report(source,path,exists):
 rows,limited=scan(source);found=unknown=0;display=[]
 for n,module in rows:
  candidates=[]
  for p in options(path,module):
   try:
    if exists(p):candidates.append(p)
   except (ValueError,OSError):pass
  if candidates:found+=1;label="lokalny kandydat: "+candidates[0]
  else:unknown+=1;label="nie potwierdzono lokalnego pliku"
  if len(display)<12:display.append(f"• wiersz {n}: {module} — {label}")
 return f"Jawne importy Python: {len(rows)}; lokalne kandydaty {found}; niepotwierdzone {unknown}."+("\n"+"\n".join(display) if display else "")+("\nKontrola ograniczona." if limited or len(rows)>12 else "")+"\nTo proste importy najwyższego poziomu, nie pełne rozwiązywanie pakietów. Brak pliku nie oznacza braku biblioteki. Nie importowałem kodu ani nie zmieniłem projektu."
def run(w,path):
 return report(w.read(path),path,lambda p:safe_path(w.root,p,must_exist=False).is_file())
