"""Conservative Godot root-scene node-path candidates; no scene instantiation."""
import re
from program_adapters import safe_path
PATH=r"[A-Za-z0-9_][A-Za-z0-9_-]*(?:/[A-Za-z0-9_][A-Za-z0-9_-]*)*"
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+ścieżki\s+węzłów\s+skryptu\s+([A-Za-z0-9_./-]{1,160}\.gd)\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?'.replace('ścieżki','(?:ścieżki|sciezki)').replace('węzłów','(?:węzłów|wezlow)'),text.strip())
 return m.groups() if m else None
def scene_nodes(text):
 known=set();root=False;partial=False
 lines=text.splitlines()
 if len(lines)>5000:raise ValueError('limit')
 if not lines or not re.fullmatch(r'\[gd_scene(?: [^\]]+)?\]',lines[0].strip()):raise ValueError('scene')
 for line in lines[1:]:
  s=line.strip()
  if not s.startswith('[node '):continue
  # Only simple node headers: any unparsed/inheritance/instancing shape holds absent paths.
  attrs=re.findall(r'([A-Za-z_][A-Za-z0-9_]*)="([^"\\\r\n]*)"',s)
  a=dict(attrs)
  if len(a)!=len(attrs) or 'instance=' in s or 'instance_placeholder=' in s or not re.fullmatch(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*")+\]',s):
   partial=True;continue
  name=a.get('name','');parent=a.get('parent')
  if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_-]*',name) or 'type' not in a:
   partial=True;continue
  if parent is None:
   if root:partial=True
   else:root=True
  elif root and (parent=='.' or parent in known):
   path=name if parent=='.' else parent+'/'+name
   if path in known:partial=True
   known.add(path)
  else:partial=True
 if not root:raise ValueError('root')
 return known,partial
def report(script,scene):
 known,partial=scene_nodes(scene);present=missing=unknown=0;rows=[]
 if len(script.splitlines())>5000:raise ValueError('limit')
 # Triple-quoted string bodies are deliberately not scanned.
 if '"""' in script or "'''" in script:raise ValueError('multiline')
 pattern=re.compile(r'^\s*(?:(?:@onready\s+)?var\s+[A-Za-z_]\w*(?:\s*:\s*[A-Za-z_]\w*)?\s*=\s*|return\s+)(?:get_node(?:_or_null)?\(\s*"('+PATH+r')"\s*\)|\$(' +PATH+r'))\s*(?:#.*)?$')
 for i,line in enumerate(script.splitlines(),1):
  m=pattern.fullmatch(line)
  if not m:continue
  path=m[1] or m[2]
  if path in known:present+=1
  elif partial:unknown+=1
  else:
   missing+=1
   if len(rows)<10:rows.append(f'• wiersz {i}: {path}')
 answer=f"Jawne ścieżki węzłów: obecne {present}, brak w deklaracjach {missing}, niepotwierdzone {unknown}."
 if rows:answer+='\n'+'\n'.join(rows)
 if partial:answer+='\nScena zawiera nieobsługiwane deklaracje; brakujące ścieżki pozostają niepotwierdzone.'
 return answer+'\nZałożenie: skrypt na korzeniu wskazanej sceny. Tylko proste przypisania/return z literalnym get_node lub $. Nie sprawdzam węzłów dynamicznych, instancjonowania ani działania silnika. Niczego nie zmieniłem.'
def run(w,req):
 def read(path,suffix):
  p=safe_path(w.root,path,{suffix})
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  return raw.decode('utf-8-sig')
 return report(read(req[0],'.gd'),read(req[1],'.tscn'))
