"""Bounded project-wide PNG texture allocation estimate, never decode pixel data."""
import os
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,clean_part
from png_info052 import header
from project_audit052 import safe_label

def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz budzet pamieci tekstur","pokaz najciezsze tekstury w pamieci","sprawdz pamiec tekstur w projekcie")
def run(w):
 root=w.root;known=[];unknown=0;limited=False;dirs=entries=0;errors=[]
 for base,folders,files in os.walk(root,followlinks=False,onerror=errors.append):
  dirs+=1
  if dirs>250:limited=True;break
  depth=len(Path(base).relative_to(root).parts)
  if depth>=4 and folders:limited=True;folders[:]=[]
  else:
   keep=[]
   for folder in sorted(folders):
    if not clean_part(folder):continue
    try:safe_path(root,(Path(base)/folder).relative_to(root).as_posix(),must_exist=False);keep.append(folder)
    except (OSError,ValueError):pass
   folders[:]=keep
  for f in sorted(files):
   entries+=1
   if entries>2000 or len(known)+unknown>=100:limited=True;break
   if not clean_part(f) or Path(f).suffix.lower()!=".png":continue
   rel=(Path(base)/f).relative_to(root).as_posix()
   try:
    p=safe_path(root,rel,{".png"})
    with p.open("rb") as stream:x,y,_,_=header(stream.read(33))
    known.append((rel,x,y,x*y*4))
   except (ValueError,OSError):unknown+=1
  if entries>2000 or len(known)+unknown>=100:limited=True;break
 if errors:limited=True
 known.sort(key=lambda t:(-t[3],t[0]));total=sum(t[3] for t in known)
 b=f"Szacunek tekstur PNG w RGBA8: {len(known)} nagłówków, razem {total} B ({total/1048576:.2f} MiB); niepotwierdzone: {unknown}."
 for p,x,y,estimate in known[:5]:b+=f"\n• {safe_label(p)} — {x} × {y}, {estimate/1048576:.2f} MiB"
 if limited or unknown:b+="\nWynik ograniczony do dostępnej części projektu."
 return b+"\nTo teoretyczny nieskompresowany rozmiar, nie faktyczne użycie RAM/VRAM ani mipmapy. Tylko nagłówki PNG z CRC, bez dekodowania i zmian."
