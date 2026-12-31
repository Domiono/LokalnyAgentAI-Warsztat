"""Static bounded inspection of resource/file calls directly inside top-level frame callbacks."""
import re,os
from natural_chat import fold
from program_adapters import safe_path,clean_part
from project_audit052 import safe_label
HOLD="Nie potwierdziłem projektu Godot. Wybierz folder z project.godot."
HEADER=re.compile(r"func\s+(_process|_physics_process)\s*\([^()]*\)\s*(?:->\s*(?:void|Variant))?\s*:\s*$")
CALL=re.compile(r"(?<![\w.])(?:ResourceLoader\s*\.\s*load|FileAccess\s*\.\s*open|DirAccess\s*\.\s*open|Image\s*\.\s*load_from_file|load)\s*\(")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 return t in ("gra sie zacina","moja gra sie zacina","dlaczego gra sie zacina","dlaczego moja gra sie zacina","sprawdz co obciaza gre w kazdej klatce","sprawdz operacje w kazdej klatce godot","sprawdz kosztowne operacje w klatkach godot")
def mask(row):
 q=None;escape=False;out=[]
 for c in row:
  if q:
   out.append(" ")
   if escape:escape=False
   elif c=="\\":escape=True
   elif c==q:q=None
  elif c in "\"'":q=c;out.append(" ")
  elif c=="#":break
  else:out.append(c)
 if q:raise ValueError("unclosed")
 return "".join(out)
def scan(text):
 lines=text.splitlines()
 if len(lines)>5000 or any(x in text for x in ('"""',"'''","\x00")):raise ValueError("unsupported")
 if any(len(x)>2048 for x in lines):raise ValueError("limit")
 masked=[mask(x) for x in lines];shadow=any(re.match(r"func\s+load\s*\(",row) for row in masked)
 callback=None;result=[];partial=False
 for no,row in enumerate(masked,1):
  if not row.strip():continue
  if not row[0].isspace():
   m=HEADER.fullmatch(row.rstrip());callback=m[1] if m else None
   if re.match(r"func\s+_(?:physics_)?process\b",row) and not m:partial=True
   continue
  if callback is None:continue
  if re.search(r"\bfunc\s*\(",row):callback=None;partial=True;continue
  for m in CALL.finditer(row):
   name=re.sub(r"\s","",m[0][:-1])
   if name=="load" and shadow:partial=True;continue
   result.append((no,callback,name))
   if len(result)>100:raise ValueError("limit")
 return result,partial
def report(paths,read,limited=False):
 rows=[];checked=failed=total=0
 if len(paths)>100:limited=True
 for p in sorted(set(paths))[:100]:
  try:
   raw=read(p)
   if len(raw)>80000:raise ValueError("limit")
   if total+len(raw)>4*1024*1024:limited=True;break
   total+=len(raw);found,partial=scan(raw.decode("utf-8-sig"));limited|=partial;checked+=1
   rows.extend((p,*r) for r in found)
  except (ValueError,OSError,UnicodeError):failed+=1
 out=[f"Sprawdziłem {checked} skryptów Godot. Bezpośrednie wywołania w funkcjach klatkowych: {len(rows)}; pominięte skrypty: {failed}."]
 for p,line,fn,call in rows[:20]:out.append(f"• {safe_label(p)}:{line} — {fn}: {call}")
 if limited or failed or len(rows)>20:out.append("Zakres niepełny.")
 if rows:out.append("Najpierw rozważ wczytanie zasobów raz poza funkcją klatkową lub operacje plikowe poza częstą pętlą. Sprawdź zmianę pomiarem czasu klatki.")
 out.append("To kandydaci z kodu, nie zmierzona przyczyna spadku FPS. Warunki, domyślna pamięć podręczna, wywołania pośrednie i dynamiczne nie są oceniane. Nie uruchamiam ani nie zmieniam projektu.")
 return "\n".join(out)
def run(w):
 try:safe_path(w.root,"project.godot",{".godot"})
 except (OSError,ValueError):return HOLD
 # Bound directories, entries, depth and text bytes independently.
 stack=[(w.root,0)];gd=[];entries=dirs=0;limited=False
 while stack:
  folder,depth=stack.pop();dirs+=1
  if dirs>250 or depth>4 or len(gd)>=100 or entries>=2000:limited=True;continue
  try:
   with os.scandir(folder) as it:
    for e in it:
     entries+=1
     if entries>2000 or len(gd)>=100:limited=True;break
     if not clean_part(e.name) or e.is_symlink():continue
     if e.is_dir(follow_symlinks=False):stack.append((e.path,depth+1))
     elif e.is_file(follow_symlinks=False) and e.name.lower().endswith(".gd"):gd.append(os.path.relpath(e.path,w.root).replace(os.sep,"/"))
  except OSError:limited=True
 def read(p):
  with safe_path(w.root,p,{".gd"}).open("rb") as f:return f.read(80001)
 return report(gd,read,limited)
