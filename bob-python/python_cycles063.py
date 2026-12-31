"""Find reachable static local import cycles, with actual source line evidence."""
import re
from collections import deque
from python_imports052 import IMPORT,FROM,options
from program_adapters import safe_path
from dependencies055 import visible
from scene_summary053 import printable
BAD="Nie potwierdziłem grafu importów Python. Wybierz istniejący plik startowy .py w projekcie."
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|znajdź|znajdz)\s+(?:cykliczne importy|cykle importów|cykle importow)\s+(?:Python\s+)?(?:od|w)\s+(?:pliku\s+)?([A-Za-z0-9_./-]{1,140}\.py)[?!]?",text.strip())
 return m[1] if m else None
def run(w,entry):
 if not printable("res://"+entry):raise ValueError(BAD)
 safe_path(w.root,entry,{".py"})
 q=deque([entry]);seen=set();graph={};partial=False;bytes_read=0
 while q and len(seen)<60:
  path=q.popleft()
  if path in seen:continue
  seen.add(path);graph[path]=[]
  try:
   with safe_path(w.root,path,{".py"}).open("rb") as f:raw=f.read(80001)
   bytes_read+=len(raw)
   if len(raw)>80000 or bytes_read>2*1024*1024:partial=True;break
   s=raw.decode("utf-8-sig")
   if '"""' in s or "'''" in s or "-----BEGIN " in s and "PRIVATE KEY-----" in s:partial=True;continue
   count=0
   for i,line in enumerate(s.splitlines(),1):
    if i>5000 or count>=100:partial=True;break
    m=IMPORT.fullmatch(line) or FROM.fullmatch(line)
    if not m:
     if re.search(r"^\s*(?:from|import)\s+|\b(?:__import__|import_module)\s*\(",line):partial=True
     continue
    count+=1;mod=m[1]
    if not visible(mod):partial=True;continue
    try:candidates=[p for p in options(path,mod) if printable("res://"+p) and safe_path(w.root,p,must_exist=False).is_file()]
    except (OSError,ValueError):partial=True;continue
    if len(candidates)==1:
     dest=candidates[0];graph[path].append((i,dest))
     if len(q)<500:q.append(dest)
     else:partial=True
    elif len(candidates)>1 or mod.startswith("."):partial=True
  except (OSError,ValueError,UnicodeError):partial=True
 if q:partial=True
 def reach(start):
  stack=[start];hit=set()
  while stack:
   v=stack.pop()
   if v in hit:continue
   hit.add(v);stack.extend(y for _,y in graph.get(v,[]) if y in graph)
  return hit
 assigned=set();groups=[]
 for p in sorted(graph):
  if p in assigned:continue
  group=sorted(x for x in reach(p) if p in reach(x));assigned.update(group)
  if len(group)>1 or any(y==p for _,y in graph[p]):groups.append(group)
 out=[f"Graf importów Python: odczytane pliki {len(graph)}; cykliczne grupy {len(groups)}."]
 for j,group in enumerate(groups[:5],1):
  out.append(f"Grupa {j}: "+", ".join(group)+".")
  edges=[f"{p}:{i} → {dest}" for p in group for i,dest in graph[p] if dest in group]
  out.extend(edges[:12])
  if len(edges)>12:out.append("Dalsze krawędzie pominięte.")
 if partial or len(groups)>5:out.append("Zakres niepełny: pominięte złożone, warunkowe lub niejednoznaczne importy albo limity.")
 if not groups:out.append("Nie wykryłem cyklu w potwierdzonych jawnych lokalnych importach.")
 out.append("To statyczne kandydaty na cykle, nie dowód błędu podczas uruchomienia. Nie uruchomiłem kodu i nie zmieniłem plików.")
 return "\n".join(out)
