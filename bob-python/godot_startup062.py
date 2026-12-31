"""Bounded read-only dependency walk from Godot entry points."""
import re
from natural_chat import fold
from program_adapters import safe_path, resource_status
from scene_summary053 import printable
from godot_missing055 import scan
from godot_preloads060 import PAT
from collections import deque
BAD="Nie potwierdziłem konfiguracji startowej. Wybierz folder z project.godot."
def request(text):
 return " ".join(fold(text).split()).rstrip(" .!?") in ("sprawdz projekt godot przed uruchomieniem","dlaczego projekt godot nie startuje","sprawdz zaleznosci startowe godot")
def roots(body):
 section="";main=[];auto={};partial=False
 for line in body.splitlines():
  line=line.strip()
  if not line or line.startswith((";","#")):continue
  if re.fullmatch(r"\[[A-Za-z0-9_./-]+\]",line):section=line[1:-1];continue
  if section not in ("application","autoload"):continue
  key,sep,val=line.partition("=");key=key.strip()
  if section=="application" and key!="run/main_scene":continue
  if not sep or not re.fullmatch(r'[A-Za-z0-9_./-]+',key):partial=True;continue
  m=re.fullmatch(r'"(\*?(?:res|uid)://[^"\\]+)"\s*(?:;.*)?',val.strip())
  if not m:partial=True;continue
  ref=m[1].lstrip("*")
  if section=="application":main.append(ref)
  elif key in auto:partial=True
  else:auto[key]=ref
 if len(main)!=1:partial=True;main=[]
 return main+list(auto.values()),partial
def script_edges(body):
 if len(body.splitlines())>5000 or '"""' in body or "'''" in body:return [],True
 edges=[];partial=False
 for line in body.splitlines():
  if line.lstrip().startswith("#"):continue
  m=PAT.fullmatch(line)
  if m:edges.append((m.group(1) or m.group(2),False))
  elif re.search(r'\b(?:preload|load)\s*\(|^\s*extends\s+[\'"]',line):partial=True
 return edges,partial
def run(w,details=None,*,config_body=None):
 def read(p):
  with safe_path(w.root,p,{".godot",".tscn",".tres",".gd"}).open("rb") as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError(BAD)
  s=raw.decode("utf-8-sig")
  if "-----BEGIN " in s and "PRIVATE KEY-----" in s:raise ValueError(BAD)
  return s,len(raw)
 body,_=read("project.godot")
 if config_body is not None:
  if not isinstance(config_body,str) or len(config_body.encode("utf-8"))>80000:raise ValueError(BAD)
  body=config_body
 entry,partial=roots(body)
 q=deque((ref,[],False) for ref in entry);seen=set();missing=[];missing_paths=[];present=set();uncertain=0;total=0;scanned=0
 while q and len(seen)<150:
  ref,chain,uid=q.popleft()
  if not printable(ref):uncertain+=1;continue
  if ref in seen:continue
  seen.add(ref);path=ref[6:];chain=chain+[path]
  st=resource_status(w.root,ref)["status"]
  if st=="missing":
   missing_paths.append((path,uid));missing.append(" → ".join(chain[:12])+(" (ma UID; możliwe przeniesienie)" if uid else ""));continue
  if st!="exists":uncertain+=1;continue
  if not path.lower().endswith((".tscn",".tres",".gd")):
   if not path.lower().endswith((".png",".jpg",".jpeg",".webp",".wav",".ogg",".mp3",".svg",".ttf",".otf")):uncertain+=1
   elif not uid:present.add(path)
   continue
  try:
   body,size=read(path);total+=size
   if total>4*1024*1024:partial=True;break
   scanned+=1
   if not uid:present.add(path)
   if path.lower().endswith(".gd"):edges,p=script_edges(body)
   else:
    hits,p=scan(body);edges=[(r,u) for _,r,u in hits]
   partial|=p
   if len(chain)>=12 or len(q)+len(edges)>1000:partial=True;continue
   q.extend((r,chain,u) for r,u in edges)
  except (OSError,ValueError,UnicodeError):uncertain+=1
 partial|=bool(q) or bool(uncertain)
 if details is not None:details.update(missing=missing_paths,present=sorted(present),partial=partial)
 out=[f"Start Godot: punkty wejścia {len(entry)}, sprawdzone ścieżki {len(seen)}, odczytane sceny/zasoby/skrypty {scanned}.\nBrakujące jawne ścieżki: {len(missing)}; niepotwierdzone: {uncertain}."]
 out.extend("• "+s for s in missing[:10])
 if missing:out.append("Najpierw sprawdź wskazane łańcuchy od sceny startowej lub autoload.")
 if partial or len(missing)>10:out.append("Zakres niepełny: UID, zasoby binarne, dynamiczne zależności lub limity mogą wymagać Godota.")
 out.append("Analiza statyczna tylko osiągalnych jawnych ścieżek, nie kompilacja ani potwierdzenie uruchomienia. Niczego nie zmieniłem.")
 return "\n".join(out)
