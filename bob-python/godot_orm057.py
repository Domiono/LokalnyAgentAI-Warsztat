"""Bounded read-only declaration audit of explicit ORM texture wiring in Godot 4 text material."""
import re
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz)\s+orm\s+w\s+materiale\s+([A-Za-z0-9_./-]{1,160}\.tres)\s+z\s+(?:teksturą|tekstura)\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?',text.strip())
 return m.groups() if m else None
HEADER=re.compile(r'\[gd_resource type="(StandardMaterial3D|ORMMaterial3D)"(?: load_steps=\d+)? format=3(?: uid="uid://[A-Za-z0-9]+")?\]')
EXT=re.compile(r'\[ext_resource type="Texture2D"(?: uid="uid://[A-Za-z0-9]+")? path="(res://[A-Za-z0-9_./-]+)" id="([A-Za-z0-9_]+)"\]')
PROP=re.compile(r'([A-Za-z0-9_]+)\s*=\s*(.+)')
SRC='https://docs.godotengine.org/en/stable/classes/class_basematerial3d.html#class-basematerial3d-property-orm-texture'
def report(source,texture):
 if len(source.encode('utf-8'))>80000 or len(source.splitlines())>5000:raise ValueError('limit')
 lines=[s.strip() for s in source.splitlines() if s.strip() and not s.lstrip().startswith(';')]
 if not lines or not (head:=HEADER.fullmatch(lines[0])):raise ValueError('unsupported header')
 ext={};props={};root=False
 for line in lines[1:]:
  if line=='[resource]' and not root:root=True;continue
  if not root:
   m=EXT.fullmatch(line)
   if not m or m[2] in ext:raise ValueError('unsupported external')
   ext[m[2]]=m[1];continue
  m=PROP.fullmatch(line)
  if not m or m[1] in props or m[1]=='script':raise ValueError('unsupported property')
  props[m[1]]=m[2]
 if not root:raise ValueError('resource')
 def wired(slot):
  m=re.fullmatch(r'ExtResource\("([A-Za-z0-9_]+)"\)',props.get(slot,''))
  return bool(m and ext.get(m[1])=='res://'+texture)
 desc='Sprawdzam deklaracje połączeń, nie zawartość PNG, import, mnożniki ani wygląd. Bez zmian plików. Źródło: '+SRC
 if head[1]=='ORMMaterial3D':
  return ('ORMMaterial3D: wskazana tekstura jest w slocie orm_texture; oczekiwane R=AO, G=roughness, B=metallic.' if wired('orm_texture') else 'ORMMaterial3D: połączenie wskazanej tekstury niepotwierdzone.')+'\n'+desc
 counts=[0,0,0];details=[]
 for name,want in [('ao',0),('roughness',1),('metallic',2)]:
  value=props.get(name+'_texture_channel','0')
  if not wired(name+'_texture') or value not in ('0','1','2','3','4') or (name=='ao' and props.get('ao_enabled','false') not in ('true','false')):
   counts[2]+=1;details.append(name+': niepotwierdzone');continue
  if name=='ao' and props.get('ao_enabled','false')!='true':
   counts[1]+=1;details.append('ao: wyłączone');continue
  got=int(value);counts[0 if got==want else 1]+=1
  details.append(name+': '+['R','G','B','A','grayscale'][got]+' (oczekiwano '+['R','G','B'][want]+')')
 return f'StandardMaterial3D: zgodne {counts[0]}, niezgodne {counts[1]}, niepotwierdzone {counts[2]}.\n'+'; '.join(details)+'.\n'+desc
def run(w,req):
 material,texture=req
 p=safe_path(w.root,texture,{'.png'})
 if not p.is_file():raise ValueError('missing texture')
 m=safe_path(w.root,material,{".tres"})
 with m.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError("limit")
 return report(raw.decode("utf-8","strict"),texture)
