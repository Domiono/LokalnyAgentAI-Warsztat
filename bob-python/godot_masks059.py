"""Static directional layer/filter comparison of two explicit Godot node declarations."""
import re
from godot_tracks057 import clean
from program_adapters import safe_path
NAME=r'[A-Za-z_][A-Za-z0-9_-]{0,63}'
TYPE=r'(?:CharacterBody|RigidBody|StaticBody|AnimatableBody|Area)(2D|3D)'
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|porównaj|porownaj)\s+maski\s+kolizji\s+('+NAME+r')\s+i\s+('+NAME+r')\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m.groups() if m else None
def report(text,a,b):
 if a==b:raise ValueError('distinct')
 lines=clean(text)
 if not lines or not re.fullmatch(r'\[gd_scene(?: [^\]]+)?\]',lines[0].strip()):raise ValueError('scene')
 nodes={a:[],b:[]};active=None
 for raw in lines[1:]:
  s=raw.strip()
  if re.match(r'^\[[A-Za-z_]',s):
   active=None
   if not s.startswith('[node '):continue
   nm=re.search(r'\bname="('+NAME+r')"',s)
   if not nm or nm[1] not in nodes:continue
   entry={'dim':None,'collision_layer':[],'collision_mask':[]};nodes[nm[1]].append(entry)
   s=re.sub(r' unique_id=[0-9]{1,20}\]$',']',s)
   attrs=re.findall(r'([A-Za-z_][A-Za-z0-9_]*)="([^"\\\r\n]*)"',s);d=dict(attrs)
   if len(d)!=len(attrs) or 'instance=' in s or not re.fullmatch(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*")+\]',s):continue
   m=re.fullmatch(TYPE,d.get('type',''))
   if m:entry['dim']=m[1];active=entry
  elif active is not None:
   m=re.fullmatch(r'(collision_layer|collision_mask)\s*=\s*(.*)',s)
   if m:active[m[1]].append(m[2])
 def data(name):
  d=nodes[name]
  if len(d)!=1 or not d[0]['dim']:raise ValueError('node')
  out=[]
  for k in ('collision_layer','collision_mask'):
   p=d[0][k]
   if len(p)!=1 or not re.fullmatch(r'[0-9]{1,10}',p[0]) or int(p[0])>0xffffffff:raise ValueError('mask')
   out.append(int(p[0]))
  return d[0]['dim'],*out
 da,la,ma=data(a);db,lb,mb=data(b)
 if da!=db:raise ValueError('dimension')
 x=ma&lb;y=mb&la
 return f'Filtry kolizji {da}: {a} warstwa {la}, maska {ma}; {b} warstwa {lb}, maska {mb}.\nMaska {a} × warstwa {b}: {x} — '+('zgodne bity' if x else 'brak wspólnych bitów')+f'\nMaska {b} × warstwa {a}: {y} — '+('zgodne bity' if y else 'brak wspólnych bitów')+'\nTo tylko jawne 32-bitowe maski, porównanie w obu kierunkach. Nie potwierdzam rzeczywistej kolizji, kształtów, monitorowania ani wartości w chwili gry. Bez zmian pliku.'
def run(w,req):
 p=safe_path(w.root,req[2],{'.tscn'})
 with p.open('rb') as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError('limit')
 return report(raw.decode('utf-8-sig'),req[0],req[1])
