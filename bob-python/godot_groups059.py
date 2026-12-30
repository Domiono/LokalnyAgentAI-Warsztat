"""Conservative explicit scene groups vs literal GDScript SceneTree group lookups."""
import re
from program_adapters import safe_path
from godot_tracks057 import clean
from project_read import scrub
NAME=r'[A-Za-z_][A-Za-z0-9_-]{0,63}'
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+grupy\s+skryptu\s+([A-Za-z0-9_./-]{1,160}\.gd)\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m.groups() if m else None
HEADER=re.compile(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*"| unique_id=[0-9]{1,20})+(?: groups=\[(?:"'+NAME+r'"(?:\s*,\s*"'+NAME+r'")*)?\])?\]')
GROUP=re.compile(r' groups=\[([^\]]*)\]\]$')
CALL=re.compile(r'^\s*(?:(?:@onready\s+)?var\s+[A-Za-z_]\w*(?:\s*:\s*[A-Za-z_]\w*)?\s*(?::?=)\s*|return\s+)get_tree\(\)\.(?:get_nodes_in_group|get_first_node_in_group|has_group)\(\s*&?"('+NAME+r')"\s*\)\s*(?:#.*)?$')
def report(script,scene):
 sl=clean(scene);code=clean(script)
 if not sl or not re.fullmatch(r'\[gd_scene(?: [^\]]+)?\]',sl[0].strip()) or '"""' in script or "'''" in script:raise ValueError('format')
 seen={};unsupported=0;nodes=0
 for line in sl[1:]:
  s=line.strip()
  if not s.startswith('[node '):continue
  if not HEADER.fullmatch(s) or ' name="' not in s or ' type="' not in s:unsupported+=1;continue
  nodes+=1;g=GROUP.search(s)
  if g:
   for name in set(re.findall(r'"('+NAME+r')"',g[1])):seen[name]=seen.get(name,0)+1
 if not nodes:raise ValueError('nodes')
 present=missing=0;rows=[]
 for i,line in enumerate(code,1):
  m=CALL.fullmatch(line)
  if not m:continue
  name=m[1];count=seen.get(name,0)
  if count:present+=1
  else:missing+=1
  if len(rows)<12 and not re.search(r'(?i)secret|token|password|credential|private_key|pesel',name) and scrub(name)==name:rows.append(f'• wiersz {i}: {name} — '+(f'jawne węzły {count}' if count else 'brak jawnej deklaracji'))
 return '\n'.join([f'Grupy Godot w scenie: {len(seen)}, sprawdzone węzły {nodes}, niepotwierdzone nagłówki {unsupported}. Wywołania z jawną grupą {present}, bez jawnej deklaracji {missing}.',*rows,'Tylko literalne get_tree().get_nodes_in_group / get_first_node_in_group / has_group i jawne nagłówki sceny. Grupy mogą być dodane dynamicznie lub pochodzić z innych scen; brak deklaracji nie dowodzi błędu. Pliki bez zmian.'])
def run(w,req):
 def read(path,suffix):
  p=safe_path(w.root,path,{suffix})
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  return raw.decode('utf-8-sig')
 return report(read(req[0],'.gd'),read(req[1],'.tscn'))
