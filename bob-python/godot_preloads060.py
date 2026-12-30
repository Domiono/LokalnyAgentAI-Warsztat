"""Read-only bounded GDScript literal preload/extends graph."""
import os,re
from program_adapters import safe_path,clean_part
from natural_chat import fold
from scene_summary053 import printable
from godot_classes060 import NAME
PAT=re.compile(r'^\s*(?:const\s+'+NAME+r'(?:\s*:\s*'+NAME+r')?\s*(?::=|=)\s*preload\s*\(\s*"([^"\\]+)"\s*\)|extends\s+"([^"\\]+)")\s*(?:#.*)?$')
def requested(text):
 return " ".join(fold(text).split()).rstrip(" .?!") in ("sprawdz cykle zaleznosci skryptow godot","sprawdz zapetlone skrypty godot","znajdz cykle preload godot","sprawdz cykle preload godot","sprawdz cykliczne zaleznosci gdscript")
def scan(s):
 if len(s.splitlines())>5000 or '"""' in s or "'''" in s or ("-----BEGIN " in s and "PRIVATE KEY-----" in s):raise ValueError("unsupported")
 links=set();partial=False
 for line in s.splitlines():
  if line.lstrip().startswith("#"):continue
  if len(line)>2048:partial=True;continue
  m=PAT.fullmatch(line)
  if m:
   p=m.group(1) or m.group(2)
   if not p.lower().endswith(".gd"):continue
   if not printable(p) or not all(clean_part(a) for a in p[6:].split("/")):partial=True;continue
   links.add(p[6:])
  elif re.search(r'\bpreload\s*\(|^\s*extends\s+[\'"]',line):partial=True
 return links,partial
def report(graph,limited,failed):
 nodes=sorted(graph);known=set(nodes);adj={n:graph[n]&known for n in nodes};outside=sum(len(graph[n]-known) for n in nodes)
 reach={n:set(adj[n]) for n in nodes}
 for k in nodes:
  for n in nodes:
   if k in reach[n]:reach[n]|=reach[k]
 groups=[];seen=set()
 for n in nodes:
  if n in reach[n] and n not in seen:
   g=[m for m in nodes if m in reach[n] and n in reach[m]];groups.append(g);seen.update(g)
 out=[f"Skrypty Godot: sprawdzone {len(nodes)}, lokalne powiązania preload/extends {sum(map(len,adj.values()))}, grupy cykli skryptów {len(groups)}, poza zakresem {outside}, pominięte {failed}."]
 for g in groups[:10]:out.append("• "+", ".join(x[:160] for x in g[:8])+(" (lista skrócona)" if len(g)>8 else ""))
 if limited or failed or outside or len(groups)>10:out.append("Zakres niepełny.")
 out.append("Tylko jawne ścieżki res:// do .gd w stałych preload i extends. Kandydaci na cykle, nie wynik kompilacji; dynamiczne i inne zależności nie są oceniane. Bez uruchamiania i zmian plików.")
 return "\n".join(out)
def run(w):
 safe_path(w.root,"project.godot",{".godot"});stack=[(w.root,0)];paths=[];entries=dirs=0;limited=False
 while stack:
  folder,depth=stack.pop();dirs+=1
  if dirs>250 or depth>4 or len(paths)>=100 or entries>=2000:limited=True;continue
  try:
   with os.scandir(folder) as it:
    for e in it:
     entries+=1
     if entries>2000 or len(paths)>=100:limited=True;break
     if not clean_part(e.name) or e.is_symlink():continue
     if e.is_dir(follow_symlinks=False):stack.append((e.path,depth+1))
     elif e.is_file(follow_symlinks=False) and e.name.lower().endswith(".gd"):
      paths.append(os.path.relpath(e.path,w.root).replace(os.sep,"/"))
  except OSError:limited=True
 graph={};total=failed=0
 for p in sorted(paths):
  try:
   with safe_path(w.root,p,{".gd"}).open("rb") as f:raw=f.read(80001)
   if len(raw)>80000:raise ValueError("limit")
   if total+len(raw)>4*1024*1024:limited=True;break
   total+=len(raw);links,partial=scan(raw.decode("utf-8-sig"));graph[p]=links;limited|=partial
  except (OSError,ValueError,UnicodeError):failed+=1
 return report(graph,limited,failed)
