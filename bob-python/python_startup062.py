"""Static bounded import closure and root requirements comparison; never execute Python."""
import re
from collections import deque
from python_imports052 import IMPORT,FROM,options
from dependencies055 import PY_SPEC,visible
from program_adapters import safe_path
from scene_summary053 import printable
BAD="Nie potwierdziłem pliku startowego Python. Wskaż .py w wybranym projekcie."
STD=set("abc argparse ast asyncio base64 bisect builtins calendar collections concurrent contextlib copy csv dataclasses datetime decimal enum functools glob gzip hashlib heapq hmac html http importlib inspect io itertools json logging math multiprocessing os pathlib pickle platform queue random re secrets shutil signal socket sqlite3 statistics string struct subprocess sys tempfile threading time traceback types typing unittest urllib uuid warnings xml zipfile zlib".split())
ALIASES={"PIL":"pillow","yaml":"pyyaml","cv2":"opencv-python","bs4":"beautifulsoup4","sklearn":"scikit-learn"}
def request(t):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz),?\s+(?:co\s+jest\s+potrzebne\s+do|czego\s+brakuje\s+do)\s+uruchomienia\s+([A-Za-z0-9_./-]{1,140}\.py)[?!]?",t.strip())
 return m[1] if m else None
def scan(s):
 if '"""' in s or "'''" in s or "-----BEGIN " in s and "PRIVATE KEY-----" in s:return [],True
 rows=[];partial=False
 for i,l in enumerate(s.splitlines(),1):
  if i>5000 or len(rows)>=100:return rows,True
  m=IMPORT.fullmatch(l) or FROM.fullmatch(l)
  if m:rows.append((i,m[1]))
  elif re.match(r"\s*(?:from|import)\s+",l) or re.search(r"\b(?:__import__|import_module)\s*\(",l):partial=True
 return rows,partial
def norm(x):return re.sub(r"[-_.]+","-",x.lower())
def run(w,entry,details=None):
 if not printable("res://"+entry):raise ValueError(BAD)
 def read(p,suffix):
  with safe_path(w.root,p,{suffix}).open("rb") as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError(BAD)
  return raw.decode("utf-8-sig"),len(raw)
 def exists(p):return printable("res://"+p) and safe_path(w.root,p,must_exist=False).is_file()
 safe_path(w.root,entry,{".py"})
 deps=set();partial=False;have=True
 try:
  body,_=read("requirements.txt",".txt")
  for l in body.splitlines():
   l=l.strip()
   if not l or l.startswith("#"):continue
   m=PY_SPEC.fullmatch(l)
   if m and visible(m[1]):deps.add(norm(m[1]))
   else:partial=True
 except (OSError,ValueError,UnicodeError):have=False;partial=True
 q=deque([entry]);seen=set();declared=set();unknown=set();std=set();relative=[];ambiguous=0;total=0
 while q and len(seen)<60:
  p=q.popleft()
  if p in seen:continue
  seen.add(p)
  try:
   s,n=read(p,".py");total+=n
   if total>2*1024*1024:partial=True;break
   rows,limited=scan(s);partial|=limited
   for line,mod in rows:
    if not visible(mod):partial=True;continue
    try:candidates=[v for v in options(p,mod) if exists(v)]
    except (OSError,ValueError):partial=True;continue
    if len(candidates)==1:
     if len(q)<500:q.append(candidates[0])
     else:partial=True
    elif len(candidates)>1:ambiguous+=1;partial=True
    elif mod.startswith("."):relative.append(f"{p}:{line} — {mod}")
    else:
     root=mod.split(".")[0]
     name=ALIASES.get(root,norm(root))
     if root in STD:std.add(root)
     elif name in deps:declared.add(root)
     else:unknown.add(root)
  except (OSError,ValueError,UnicodeError):partial=True
 if details is not None:details.update(unknown=sorted(unknown),have=have,partial=partial or bool(q))
 out=[f"Start Python: sprawdzone lokalne pliki {len(seen)}. requirements.txt: {'odczytano' if have else 'nie potwierdzono'}.",
      f"Rozpoznane standardowe importy: {len(std)}; zgodne nazwy z deklaracją: {len(declared)}; bez potwierdzonej deklaracji: {len(unknown)}; względne bez lokalnego kandydata: {len(relative)}; niejednoznaczne: {ambiguous}."]
 if declared:out.append("• Deklarowane: "+", ".join(sorted(declared)[:15])+".")
 if unknown:out.append("• Do sprawdzenia: "+", ".join(sorted(unknown)[:15])+".")
 out.extend("• "+v for v in relative[:10])
 if partial or q or max(len(declared),len(unknown),len(relative))>15:out.append("Zakres niepełny: złożone/dynamiczne importy, deklaracje lub limity.")
 out.append("To kandydaci na podstawie jawnych importów i nazw pakietów, nie dowód braku instalacji ani zgodności wersji. Nie uruchomiłem kodu, nie instalowałem i nie zmieniłem plików.")
 return "\n".join(out)
