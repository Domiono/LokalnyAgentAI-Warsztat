"""Static audit of explicit CollisionShape2D/3D declarations in a single scene."""
import re
from godot_tracks057 import clean
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:kształty|ksztalty)\s+kolizji\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m[1] if m else None
def report(text):
 lines=clean(text)
 if not lines or not re.fullmatch(r'\[gd_scene(?: [^\]]+)?\]',lines[0].strip()):raise ValueError('scene')
 ids={'SubResource':set(),'ExtResource':set()};nodes=[];active=None;partial=False
 for i,raw in enumerate(lines[1:],2):
  s=raw.strip()
  if re.match(r'^\[[A-Za-z_]',s):
   active=None
   m=re.fullmatch(r'\[(sub_resource|ext_resource)\s+.+\]',s)
   if m:
    r=re.search(r'\bid="([A-Za-z0-9_.-]{1,100})"',s)
    if r:ids['SubResource' if m[1]=='sub_resource' else 'ExtResource'].add(r[1])
    else:partial=True
   if s.startswith('[node '):
    s=re.sub(r' unique_id=[0-9]{1,20}\]$',']',s)
    attrs=re.findall(r'([A-Za-z_][A-Za-z0-9_]*)="([^"\\\r\n]*)"',s);a=dict(attrs)
    if len(a)!=len(attrs) or 'instance=' in s or not re.fullmatch(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*")+\]',s):
     partial=True;continue
    typ=a.get('type','')
    if typ not in ('CollisionShape2D','CollisionShape3D'):continue
    if len(nodes)>=100:partial=True;continue
    active={'line':i,'shape':[],'disabled':[]};nodes.append(active)
  elif active is not None:
   m=re.match(r'^(shape|disabled)\s*=\s*(.*)$',s)
   if m:active[m[1]].append(m[2].strip())
 configured=empty=disabled=unknown=0;rows=[]
 for d in nodes:
  line=d['line'];s=d['shape'];off=d['disabled'];state=''
  if len(s)>1 or len(off)>1 or off and off[0] not in ('true','false'):
   unknown+=1;state='niepotwierdzona deklaracja'
  elif off==['true']:
   disabled+=1;state='jawnie wyłączony'
  elif not s or s==['null']:
   empty+=1;state='brak jawnego shape'
  else:
   m=re.fullmatch(r'(SubResource|ExtResource)\("([A-Za-z0-9_.-]{1,100})"\)',s[0])
   if m and m[2] in ids[m[1]]:configured+=1;state='jawne odwołanie do zasobu'
   else:unknown+=1;state='niepotwierdzone odwołanie shape'
  if state!='jawne odwołanie do zasobu' and len(rows)<12:rows.append(f'• wiersz {line}: {state}')
 return f'CollisionShape2D/3D: węzły {len(nodes)}, jawne odwołania {configured}, brak jawnego shape {empty}, wyłączone {disabled}, niepotwierdzone {unknown}.'+('\n'+'\n'.join(rows) if rows else '')+('\nScena zawiera nieobsługiwane deklaracje lub instancje; wynik ograniczony.' if partial else '')+'\nTylko jawne deklaracje w tym pliku. Nie potwierdzam geometrii, warstw, przypisań w czasie gry ani działania kolizji. Bez zmian.'
def run(w,path):
 p=safe_path(w.root,path,{'.tscn'})
 with p.open('rb') as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError('limit')
 return report(raw.decode('utf-8-sig'))
