"""Bounded metadata-only project storage audit; no file content reads."""
import os,re
from pathlib import Path
from program_adapters import safe_path,clean_part
from agent import EXTS
from project_audit052 import safe_label
ASSETS={".godot",".tscn",".tres",".glb",".gltf",".blend",".fbx",".obj",".png",".jpg",".jpeg",".webp",".wav",".ogg",".mp3"}
def request(text):
 from natural_chat import fold
 t=fold(text).rstrip(" ?!.")
 return bool(re.fullmatch(r"(?:(?:pokaz|znajdz|sprawdz|wymien) (?:mi )?(?:najwieksze|najciezsze) pliki (?:w projekcie|projektu)|ktore pliki (?:w projekcie|projektu) sa najwieksze|ile miejsca zajmuja pliki projektu)",t))
def run(w):
 root=w.root;known=[];unknown=0;limited=False;dirs=entries=0
 errors=[]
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
   if not clean_part(f) or Path(f).suffix.lower() not in EXTS|ASSETS:continue
   rel=(Path(base)/f).relative_to(root).as_posix()
   try:
    file=safe_path(root,rel);size=file.stat().st_size
    if size<0:unknown+=1
    else:known.append((rel,size))
   except (ValueError,OSError):unknown+=1
  if entries>2000 or len(known)+unknown>=100:break
 if len(known)+unknown>=100 or errors:limited=True
 known.sort(key=lambda x:(-x[1],x[0]))
 answer=f"Rozmiary na dysku: {len(known)} plików, razem {sum(v for _,v in known)} B; nieznany rozmiar: {unknown}."
 for k,v in known[:5]:answer+=f"\n• {safe_label(k)} — {v} B"
 if limited or unknown:answer+="\nWynik ograniczony do dostępnej części projektu."
 return answer+"\nMetadane plików, nie zużycie RAM ani VRAM. Nie czytałem zawartości ani nie zmieniałem projektu."
