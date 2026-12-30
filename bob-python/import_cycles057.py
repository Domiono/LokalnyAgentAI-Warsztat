"""Bounded candidate graph of direct top-level Python modules, no import execution."""
import os,re
from program_adapters import safe_path
from natural_chat import fold
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
FILE=re.compile(r"("+NAME+r")\.py")
IMP=re.compile(r"import\s+("+NAME+r")(?:\s+as\s+"+NAME+r")?\s*(?:#.*)?$")
FROM=re.compile(r"from\s+("+NAME+r")\s+import\s+[^#]+(?:#.*)?$")
def requested(text):return fold(text).rstrip(" ?!.") in ("sprawdz cykle importow python","znajdz cykle importow python","sprawdz zapetlone importy python")
def imports(text):
 lines=text.splitlines()
 if len(lines)>5000:raise ValueError('limit')
 found=set();partial=False
 # Unambiguous standalone module docstring, otherwise hold multiline string files.
 doc=None
 for l in lines:
  if doc:
   if doc in l:
    if l.strip()!=doc:raise ValueError('multiline')
    doc=None
   continue
  if '"""' in l or "'''" in l:
   s=l.strip();quote='"""' if s.startswith('"""') else "'''" if s.startswith("'''") else None
   if quote and s==quote:doc=quote;continue
   if quote and s.endswith(quote) and len(s)>=6 and s.count(quote)==2:continue
   raise ValueError('multiline')
  if l.startswith(('import ','from ')):
   m=IMP.fullmatch(l) or FROM.fullmatch(l)
   if m:found.add(m[1])
   else:partial=True
 if doc:raise ValueError('multiline')
 return found,partial
def report(graph,partial,skipped):
 valid=sorted(graph);adj={n:set(graph[n])&set(valid) for n in valid}
 reach={n:set(adj[n]) for n in valid}
 for k in valid:
  for n in valid:
   if k in reach[n]:reach[n]|=reach[k]
 groups=[]
 for n in valid:
  if n in reach[n] and not any(n in g for g in groups):groups.append([m for m in valid if m in reach[n] and n in reach[m]])
 out=f"Moduły Python: sprawdzone {len(valid)}, lokalne powiązania {sum(map(len,adj.values()))}, grupy cykli importów {len(groups)}, pominięte {skipped}."
 if groups:out+="\n"+"\n".join("• "+", ".join(g) for g in groups[:10])
 if partial or skipped or len(groups)>10:out+="\nZakres niepełny."
 return out+"\nTylko bezpośrednie importy na początku wiersza w prostych plikach .py w głównym folderze. Cykle są kandydatami, nie dowodem błędu podczas uruchomienia. Bez importowania kodu i bez zmian."
def run(w):
 files=[];partial=False;skipped=total=0;graph={}
 with os.scandir(w.root) as it:
  for i,e in enumerate(it):
   if i>=2000:partial=True;break
   if FILE.fullmatch(e.name) and not e.name.startswith('__') and e.is_file(follow_symlinks=False):files.append(e.name)
 for f in sorted(files)[:40]:
  try:
   with safe_path(w.root,f,{'.py'}).open('rb') as r:raw=r.read(80001)
   if len(raw)>80000:raise ValueError('limit')
   if total+len(raw)>2000000:partial=True;break
   total+=len(raw);names,p=imports(raw.decode('utf-8-sig'));graph[f[:-3]]=names;partial|=p
  except (OSError,ValueError,UnicodeError):skipped+=1
 return report(graph,partial or len(files)>40,skipped)
