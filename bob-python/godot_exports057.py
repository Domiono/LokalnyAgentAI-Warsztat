"""Read-only comparison of simple exported variables with explicit root scene values."""
import re
from program_adapters import safe_path
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
DECL=re.compile(r"^@export\s+var\s+("+NAME+r")(?:\s*:\s*"+NAME+r")?\s*(?::?=\s*[^#]+)?\s*(?:#.*)?$")
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+(?:parametry|właściwości|wlasciwosci)\s+eksportowane\s+skryptu\s+([A-Za-z0-9_./-]{1,160}\.gd)\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)[?!]?',text.strip())
 return m.groups() if m else None
def report(script,scene,path):
 lines=scene.splitlines();code=script.splitlines()
 if not lines or len(lines)>5000 or len(code)>5000 or not re.fullmatch(r'\[gd_scene(?: [^\]]+)?\]',lines[0].strip()):raise ValueError('scene')
 if '"""' in script or "'''" in script or any(re.match(r"^\s*class\s+",l) for l in code):raise ValueError('script')
 names=[];unsupported=0
 for line in code:
  m=DECL.fullmatch(line)
  if m:
   if m[1] in names:raise ValueError('duplicate')
   names.append(m[1])
  elif line.startswith('@export'):unsupported+=1
 refs={};props=set();root=False;active=False;ref=None
 for l in lines[1:]:
  s=l.strip()
  if s.startswith('[ext_resource '):
   attrs=dict(re.findall(r'([A-Za-z_][A-Za-z0-9_]*)="([^"\\\r\n]*)"',s))
   if attrs.get('type')=='Script' and 'id' in attrs and 'path' in attrs:
    if attrs['id'] in refs:raise ValueError('duplicate')
    refs[attrs['id']]=attrs['path']
  if s.startswith('[node ') and not root:
   if not re.fullmatch(r'\[node(?: [A-Za-z_][A-Za-z0-9_]*="[^"\\\r\n]*")+\]',s) or ' parent=' in s or ' type=' not in s or ' name=' not in s:raise ValueError('root')
   root=active=True;continue
  if s.startswith('['):active=False
  if not active:continue
  m=re.fullmatch(r'('+NAME+r')\s*=\s*(.+)',s)
  if not m:continue
  key=m[1]
  if key in props:raise ValueError('duplicate')
  props.add(key)
  if key=='script':
   x=re.fullmatch(r'ExtResource\("([^"\\]+)"\)',m[2])
   if not x:raise ValueError('ref')
   ref=x[1]
 if not root or not ref or refs.get(ref)!='res://'+path:raise ValueError('root script')
 set_names=[n for n in names if n in props];unset=[n for n in names if n not in props]
 return (f"Eksportowane parametry: {len(names)}, wpisane na korzeniu sceny {len(set_names)}, bez jawnej wartości w scenie {len(unset)}.\n"
         +"Wpisane: "+(", ".join(set_names[:15]) or "—")+"\nBez wpisu: "+(", ".join(unset[:15]) or "—")
         +f"\nNieobsługiwane deklaracje @export: {unsupported}. Tylko proste @export var i potwierdzony skrypt korzenia; brak wpisu nie jest błędem oraz nie przesądza o wartości w grze. Niczego nie zmieniłem.")
def run(w,req):
 def read(path,suffix):
  p=safe_path(w.root,path,{suffix})
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  return raw.decode('utf-8-sig')
 return report(read(req[0],'.gd'),read(req[1],'.tscn'),req[0])
