"""Bounded PackedScene declaration graph, no Godot execution or changes."""
import os,re
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,clean_part
from godot_missing055 import RESOURCE,ATTR
from scene_summary053 import printable
from project_audit052 import LIMIT,MAX_BYTES,safe_label
HEADER=re.compile(r'\[gd_scene(?:\s+[^\]]*)?\]')
def requested(text):return fold(text).rstrip(' ?!.') in ('sprawdz cykle scen godot','znajdz cykle scen godot','sprawdz zapetlone sceny godot')
def scan(text):
 if '-----BEGIN ' in text and 'PRIVATE KEY-----' in text:raise ValueError('key')
 started=False;partial=False;links=set();seen=0
 for n,raw in enumerate(text.splitlines(),1):
  if n>5000 or seen>=100:return links,True
  line=raw.strip()
  if not line or line.startswith((';','#')):continue
  if len(line)>2048:return links,True
  if not started:
   if not HEADER.fullmatch(line):raise ValueError('not scene')
   started=True;continue
  if not line.startswith('[ext_resource'):break
  seen+=1
  if not RESOURCE.fullmatch(line):partial=True;continue
  items=ATTR.findall(line);attrs=dict(items)
  if len(items)!=len(attrs) or 'path' not in attrs or 'type' not in attrs:partial=True;continue
  if attrs['type']!='PackedScene':continue
  p=attrs['path']
  if not printable(p) or not p.lower().endswith('.tscn'):partial=True;continue
  links.add(p[6:])
 if not started:raise ValueError('header')
 return links,partial
def report(graph,limited,failed):
 nodes=sorted(graph);known=set(nodes);adj={n:graph[n]&known for n in nodes};outside=sum(len(graph[n]-known) for n in nodes);reach={n:set(adj[n]) for n in nodes}
 for k in nodes:
  for n in nodes:
   if k in reach[n]:reach[n]|=reach[k]
 groups=[];seen=set()
 for n in nodes:
  if n in reach[n] and n not in seen:
   group=[m for m in nodes if m in reach[n] and n in reach[m]];groups.append(group);seen.update(group)
 out=[f'Sceny Godot: sprawdzone {len(nodes)}, lokalne powiązania PackedScene {sum(map(len,adj.values()))}, grupy cykli scen {len(groups)}, poza zakresem {outside}, pominięte {failed}.']
 for g in groups[:10]:out.append('• '+', '.join(safe_label(x) for x in g[:8])+(' (lista skrócona)' if len(g)>8 else ''))
 if limited or failed or outside or len(groups)>10:out.append('Zakres niepełny; brak wykrytego cyklu nie dowodzi jego braku w całym projekcie.')
 out.append('Tylko jawne deklaracje PackedScene w nagłówkach .tscn; kandydaci na cykle, nie potwierdzenie błędu silnika ani użycia instancji. UID może wskazywać inny zasób. Bez uruchamiania i zmian.')
 return '\n'.join(out)
def run(w):
 safe_path(w.root,'project.godot',{'.godot'});files=[];limited=False;dirs=entries=0;errors=[]
 for base,folders,names in os.walk(w.root,followlinks=False,onerror=errors.append):
  dirs+=1
  if dirs>250:limited=True;break
  depth=len(Path(base).relative_to(w.root).parts)
  if depth>=4 and folders:limited=True;folders[:]=[]
  else:
   kept=[]
   for folder in sorted(folders):
    if not clean_part(folder):continue
    try:safe_path(w.root,(Path(base)/folder).relative_to(w.root).as_posix(),must_exist=False);kept.append(folder)
    except (OSError,ValueError):pass
   folders[:]=kept
  for name in sorted(names):
   entries+=1
   if entries>2000 or len(files)>LIMIT:limited=True;break
   p=(Path(base)/name).relative_to(w.root).as_posix()
   if name.lower().endswith('.tscn') and printable('res://'+p):files.append(p)
  if entries>2000 or len(files)>LIMIT:break
 graph={};total=failed=0;limited|=bool(errors) or len(files)>LIMIT
 for p in sorted(files)[:LIMIT]:
  try:
   with safe_path(w.root,p,{'.tscn'}).open('rb') as f:raw=f.read(80001)
   if len(raw)>80000:raise ValueError('limit')
   if total+len(raw)>MAX_BYTES:limited=True;break
   total+=len(raw);links,partial=scan(raw.decode('utf-8-sig'));graph[p]=links;limited|=partial
  except (OSError,ValueError,UnicodeError):failed+=1
 return report(graph,limited,failed)
