"""Bounded project-wide audit of serialized Godot external-resource headers."""
import os,re
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,resource_status,clean_part
from project_audit052 import safe_label,LIMIT,MAX_BYTES
from scene_summary053 import printable
HEADER=re.compile(r"\[(?:gd_scene|gd_resource)(?:\s+[^\]]*)?\]")
RESOURCE=re.compile(r'\[ext_resource(?:\s+[A-Za-z_][A-Za-z0-9_]*\s*=\s*"[^"\\\r\n]*")+\s*\]')
ATTR=re.compile(r'([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"([^"\\\r\n]*)"')
def requested(text):
 return fold(text).rstrip(" ?!.") in ("sprawdz brakujace zasoby scen godot","znajdz brakujace zasoby scen godot","sprawdz brakujace zasoby w scenach godot")
def scan(source):
 lines=source.splitlines();start=False;hits=[];partial=False
 for n,line in enumerate(lines,1):
  if n>5000 or len(hits)>=100:return hits,True
  line=line.strip()
  if not line or line.startswith((";","#")):continue
  if len(line)>2048:return hits,True
  if not start:
   if not HEADER.fullmatch(line):return [],True
   start=True;continue
  if not line.startswith("[ext_resource"):break
  if not RESOURCE.fullmatch(line):partial=True;continue
  pairs=ATTR.findall(line);attrs=dict(pairs)
  if len(attrs)!=len(pairs) or "path" not in attrs:partial=True;continue
  hits.append((n,attrs["path"],bool(attrs.get("uid"))))
 return hits,partial or not start
STALE="Stan sprawdzanych ścieżek zasobów zmienił się podczas kontroli. Powtórz audyt scen Godot. Nie potwierdzam poprzedniego wyniku."
def run(w):
 safe_path(w.root,"project.godot",{".godot"})
 files=[];limited=False;dirs=entries=0;errors=[]
 for base,folders,names in os.walk(w.root,followlinks=False,onerror=errors.append):
  dirs+=1
  if dirs>250:limited=True;break
  depth=len(Path(base).relative_to(w.root).parts)
  if depth>=4 and folders:limited=True;folders[:]=[]
  else:
   kept=[]
   for folder in sorted(folders):
    if not clean_part(folder):continue
    try:safe_path(w.root,(Path(base)/folder).relative_to(w.root).as_posix(),must_exist=False);kept.append(folder)
    except (OSError,ValueError):pass
   folders[:]=kept
  for name in sorted(names):
   entries+=1
   if entries>2000 or len(files)>LIMIT:limited=True;break
   if name.lower().endswith((".tscn",".tres")) and clean_part(name):files.append((Path(base)/name).relative_to(w.root).as_posix())
  if entries>2000 or len(files)>LIMIT:break
 limited|=bool(errors) or len(files)>LIMIT;total=scanned=failed=refs=missing=uid=unconfirmed=0;rows=[];states={}
 for path in files[:LIMIT]:
  try:
   with safe_path(w.root,path,{".tscn",".tres"}).open("rb") as f:raw=f.read(80001)
   if len(raw)>80000:raise ValueError("Plik zbyt duży.")
   if total+len(raw)>MAX_BYTES:limited=True;break
   total+=len(raw);body=raw.decode("utf-8-sig");scanned+=1
   if "-----BEGIN " in body and "PRIVATE KEY-----" in body:limited=True;continue
   hits,partial=scan(body);limited|=partial
   for n,ref,has_uid in hits:
    refs+=1
    if not printable(ref):
     unconfirmed+=1;continue
    # Same literal path within this bounded audit only. Count every
    # declaration, but do not repeat expensive path resolution per occurrence.
    if ref not in states:states[ref]=resource_status(w.root,ref)["status"]
    status=states[ref]
    if status=="missing":
     missing+=1;uid+=int(has_uid)
     if len(rows)<15:rows.append(f"• {safe_label(path)}:{n} — {ref}"+(" (ma UID)" if has_uid else ""))
    elif status!="exists":unconfirmed+=1
  except (ValueError,OSError,UnicodeError):failed+=1
 # Fresh state check for every observed path; refuse a mixed report.
 if any(resource_status(w.root,ref)["status"]!=state for ref,state in states.items()):return STALE
 answer=f"Brakujące ścieżki zasobów scen Godot: {missing} (z UID: {uid}); sprawdzone odwołania: {refs}; niepotwierdzone: {unconfirmed}. Sprawdzono {scanned} plików scen/zasobów; niedostępne: {failed}."
 if rows:answer+="\n"+"\n".join(rows)
 if limited or failed or missing>15:answer+="\nWynik ograniczony; nie sprawdzono wszystkich deklaracji."
 return answer+"\nTo tylko jawne ścieżki nagłówków ext_resource. UID może wskazywać przeniesiony zasób; nie potwierdzam błędu silnika. Niczego nie uruchomiłem ani nie zmieniłem."
