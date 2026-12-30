"""Bounded track-target audit: standalone Animation .tres against explicit scene root."""
import re
from godot_nodes057 import scene_nodes,PATH
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+(?:cele|ścieżki|sciezki)\s+(?:ścieżek|sciezek|tracków|trackow)?\s*animacji\s+([A-Za-z0-9_./-]{1,160}\.tres)\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m.groups() if m else None
def clean(text):
 if len(text)>80000 or ('-----BEGIN ' in text and 'PRIVATE KEY-----' in text):raise ValueError('limit')
 lines=text.lstrip('\ufeff').splitlines()
 if len(lines)>5000:raise ValueError('limit')
 for raw in lines:
  quoted=escaped=False
  for c in raw:
   if escaped:escaped=False;continue
   if quoted and c=='\\':escaped=True;continue
   if not quoted and c==';':break
   if c=='"':quoted=not quoted
  if quoted:raise ValueError('multiline')
 return lines
def report(animation,scene):
 lines=clean(animation);sl=clean(scene)
 if not lines or not re.fullmatch(r'\[gd_resource type="Animation"(?: [^\]]+)?\]',lines[0]):raise ValueError('resource')
 # Godot 4.8 serializes numeric unique_id for normal node declarations.
 # Strip only the exact terminal unquoted numeric attribute.
 sl=[re.sub(r' unique_id=[0-9]{1,20}\]$',']',l) if l.startswith('[node ') else l for l in sl]
 known,partial=scene_nodes('\n'.join(sl))
 paths={};decl=set();active=False;resource_seen=False
 for i,line in enumerate(lines[1:],2):
  if re.match(r'^\[[A-Za-z_]',line):
   active=line=='[resource]'
   if active:
    if resource_seen:raise ValueError('duplicate resource')
    resource_seen=True
  if not active:continue
  m=re.match(r'^tracks/([0-9]{1,4})/',line)
  if not m:continue
  k=int(m[1]);decl.add(k)
  if re.match(r'^tracks/[0-9]{1,4}/path\s*=',line):
   if k in paths:raise ValueError('duplicate path')
   v=re.fullmatch(r'tracks/[0-9]{1,4}/path\s*=\s*NodePath\("([^"\\\r\n]{1,250})"\)',line)
   paths[k]=(v[1].split(':',1)[0] if v else None,i)
 if not resource_seen or not decl or len(decl)>250:raise ValueError('tracks')
 present=missing=unknown=0;rows=[]
 for k in sorted(decl):
  path,line=paths.get(k,(None,0))
  if path=='.' or (path is not None and path in known):present+=1
  elif partial or not path or not re.fullmatch(PATH,path):unknown+=1
  else:
   missing+=1
   if len(rows)<10:rows.append(f'• ścieżka {k} (wiersz {line})')
 return (f"Cele ścieżek animacji: obecne węzły {present}, brak w deklaracjach {missing}, niepotwierdzone {unknown}."+
 ('\n'+'\n'.join(rows) if rows else '')+
 '\nZałożenie: AnimationPlayer używa korzenia wskazanej sceny jako root_node. Tylko nazwy węzłów; nie potwierdzam kości, właściwości, klatek, instancjonowania ani odtwarzania. Pliki bez zmian.')
def run(w,req):
 def read(path,suffix):
  p=safe_path(w.root,path,{suffix})
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  return raw.decode('utf-8-sig')
 return report(read(req[0],'.tres'),read(req[1],'.tscn'))
