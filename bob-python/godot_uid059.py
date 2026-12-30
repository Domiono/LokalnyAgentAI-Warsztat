"""Read-only bounded audit of .uid sidecars in selected Godot project."""
import os,re
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,clean_part
from project_audit052 import safe_label
def requested(text):
 return fold(text).rstrip(' ?!.') in ('sprawdz duplikaty uid w projekcie godot','sprawdz identyfikatory uid godot','znajdz powtorzone uid w godot')
def report(paths,read,exists,limited=False):
 groups={};orphans=[];unknown=checked=0
 for p in paths[:100]:
  try:
   raw=read(p)
   if len(raw)>128:raise ValueError('limit')
   val=raw.decode('ascii').strip()
   if not re.fullmatch(r'uid://[a-z0-9]{1,32}',val):raise ValueError('format')
   groups.setdefault(val,[]).append(p);checked+=1
   if not exists(p[:-4]):orphans.append(p)
  except (OSError,ValueError,UnicodeError):unknown+=1
 dup=[(val,ps) for val,ps in groups.items() if len(ps)>1]
 rows=[f'{val}: '+', '.join(safe_label(p) for p in ps[:6]) for val,ps in dup[:10]]
 for p in orphans[:10]:rows.append('Brak pliku bazowego: '+safe_label(p))
 return '\n'.join([f'Godot .uid: odczytane {checked}, powtarzające się identyfikatory {len(dup)}, brak pliku bazowego {len(orphans)}, niepotwierdzone {unknown}.',*rows,('Odczyt ograniczony do części projektu. ' if limited or len(paths)>100 or unknown else '')+'Tylko jawne pliki .uid; nie sprawdzam bazy UID silnika ani konfliktów osadzonych w scenach. Nie zmieniam i nie usuwam plików.'])
def run(w):
 safe_path(w.root,'project.godot',{'.godot'});paths=[];dirs=entries=0;limited=False;errors=[]
 for base,folders,names in os.walk(w.root,followlinks=False,onerror=errors.append):
  dirs+=1
  if dirs>250:limited=True;break
  depth=len(Path(base).relative_to(w.root).parts)
  if depth>=4 and folders:limited=True;folders[:]=[]
  else:
   keep=[]
   for folder in sorted(folders):
    try:safe_path(w.root,(Path(base)/folder).relative_to(w.root).as_posix(),must_exist=False);keep.append(folder)
    except (OSError,ValueError):pass
   folders[:]=keep
  for name in sorted(names):
   entries+=1
   if entries>2000 or len(paths)>=100:limited=True;break
   if name.endswith('.uid') and clean_part(name):paths.append((Path(base)/name).relative_to(w.root).as_posix())
  if entries>2000 or len(paths)>=100:limited=True;break
 def read(p):
  with safe_path(w.root,p,{'.uid'}).open('rb') as f:return f.read(129)
 def exists(p):return safe_path(w.root,p,must_exist=False).is_file()
 return report(paths,read,exists,limited or bool(errors))
