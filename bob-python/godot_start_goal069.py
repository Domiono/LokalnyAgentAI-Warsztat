"""Reviewed exact Godot startup config path repair using existing dependency walk."""
import re,hashlib
from pathlib import PurePosixPath
from natural_chat import fold
from cwd_path_goal069 import allowed as cwd_allowed
from godot_startup062 import roots,run,request as legacy_request
from godot_signal_repair066 import read_bytes
from asset_usage061 import inventory
from program_adapters import safe_path,resource_status
from project_audit052 import safe_label
from example_memory059 import digest
HOLD="Nie potwierdziłem jednego brakującego punktu startowego Godot i jednoznacznej lokalnej ścieżki zastępczej. Niczego nie zmieniłem."
STALE="Konfiguracja startowa, zależności lub zakres projektu Godot zmieniły się podczas kontroli. Ponów diagnozę."
SECTION=re.compile(r"\s*\[([A-Za-z0-9_./-]+)\]\s*")
PATH=r"[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\.(?:tscn|gd)"
LINE=re.compile(r'(\s*([A-Za-z0-9_./-]+)\s*=\s*"\*?res://)('+PATH+r')("\s*(?:;[^\r\n]*)?)')
def valid(p):
 return bool(p and len(p)<=160 and re.fullmatch(PATH,p) and not any(x.startswith(".") or any(y in x.lower() for y in ("secret","credential","password","token","private_key")) for x in p.split("/")))
def allowed(goal):
 return cwd_allowed(re.sub(r"(?iu)\bnie uruchamia si[eę]\b","nie startuje",goal))
def request(goal):
 if not isinstance(goal,str) or len(goal)>300 or allowed(goal) is None or legacy_request(goal):return False
 t=fold(goal)
 return bool(re.search(r"\b(?:godot|gra|grze|projekt\w*)\b",t) and re.search(r"\b(?:start\w*|uruchami\w*|uruchomieni\w*|scen\w*|autoload\w*|startow\w*)\b",t) and re.search(r"\b(?:nie|blad\w*|brak\w*|przenies\w*|przemies\w*|gubi\w*)\b",t) and re.search(r"\b(?:godot|autoload\w*|scen\w*)\b",t) and not re.search(r"\b(?:a potem|nastepnie|rownoczesnie|oraz)\b",t))
def config(body):
 if len(body.encode("utf-8"))>80000 or "\r" in body.replace("\r\n","") or "\0" in body or "-----BEGIN " in body:return None
 refs,partial=roots(body)
 if partial or len(refs)<1 or len(refs)>12:return None
 lines=body.splitlines(keepends=True);section="";sections=set();entries=[];version=0
 for i,line in enumerate(lines):
  x=line.rstrip("\r\n");t=x.strip()
  if not t or t.startswith((";","#")):continue
  if t=="config_version=5" and not section:version+=1;continue
  m=SECTION.fullmatch(x)
  if m:
   section=m[1]
   if section in ("application","autoload") and section in sections:return None
   sections.add(section);continue
  if section not in ("application","autoload"):continue
  if section=="application":
   key=t.partition("=")[0].strip()
   if key=="run/main_loop_type":return None
   if key!="run/main_scene":continue
  m=LINE.fullmatch(x)
  if not m or not valid(m[3]):return None
  if section=="application" and (not m[3].endswith(".tscn") or "*res://" in m[1]):return None
  entries.append((i,m[2],m[3],m.start(3),m.end(3)))
 if version!=1 or [p for _,_,p,_,_ in entries]!=[x[6:] for x in refs] or len({p for _,_,p,_,_ in entries})!=len(entries):return None
 return entries
def select(body,paths,exists):
 entries=config(body)
 if entries is None:return None
 missing=[r for r in entries if not exists(r[2])]
 if len(missing)!=1:return None
 line,key,old,start,end=missing[0]
 basename=PurePosixPath(old).name
 candidates=[p for p in paths if PurePosixPath(p).name.casefold()==basename.casefold()]
 if len(candidates)!=1 or not valid(candidates[0]) or PurePosixPath(candidates[0]).name!=basename or not exists(candidates[0]):return None
 target=candidates[0];lines=body.splitlines(keepends=True);lines[line]=lines[line][:start]+target+lines[line][end:];new="".join(lines)
 after=config(new)
 if after is None or [r[2] for r in after]!=[target if r[2]==old else r[2] for r in entries]:return None
 return old,target,new,line+1,key
def scan(chat,goal):
 w=chat.s.w;project=chat.project_key();paths,limited=inventory(w.root);paths=sorted(paths)
 if limited or len(paths)>40:return None
 source=read_bytes(w,"project.godot").decode("utf-8")
 def exists(p):
  st=resource_status(w.root,"res://"+p)["status"]
  if st not in ("exists","missing"):raise ValueError(HOLD)
  return st=="exists"
 r=select(source,paths,exists)
 if r is None:return None
 old,target,new,line,key=r
 initial={};after={};run(w,initial)
 if initial.get("partial") or initial.get("missing")!=[(old,False)]:return None
 run(w,after,config_body=new)
 if after.get("partial") or after.get("missing") or target not in after.get("present",[]):return None
 # Capture exact reachable textual files, and verify all other reference
 # existence through a second complete closure (no binary content claims).
 def fingerprint():
  selected=sorted(set(initial["present"])|set(after["present"]));out={}
  for p in selected:
   if not exists(p):raise RuntimeError(STALE)
   if p.endswith((".tscn",".tres",".gd")):
    with safe_path(w.root,p,{".tscn",".tres",".gd"}).open("rb") as f:b=f.read(80001)
    if len(b)>80000:raise ValueError(HOLD)
    if p.endswith((".tscn",".tres")):
     from godot_missing055 import scan as resource_refs
     hits,partial=resource_refs(b.decode("utf-8-sig"))
     if partial or any(uid for _,_,uid in hits):raise ValueError(HOLD)
    out[p]=hashlib.sha256(b).hexdigest()
   else:out[p]="exists"
  return out
 marks=fingerprint();again={};again_after={};run(w,again);run(w,again_after,config_body=new)
 if chat.project_key()!=project or sorted(inventory(w.root)[0])!=paths or inventory(w.root)[1] or read_bytes(w,"project.godot").decode("utf-8")!=source or initial!=again or after!=again_after or fingerprint()!=marks or exists(old):raise RuntimeError(STALE)
 m={"project":project,"goal":goal,"paths":digest(str(paths)),"files":marks,"path":"project.godot","new":digest(new),"source":digest(source),"old_ref":old,"target":target}
 msg=f"W project.godot:{line} punkt startowy {safe_label(key)} wskazuje brakujący plik {safe_label(old)}. Jedyny dostępny plik o identycznej nazwie to {safe_label(target)}. Po zmianie samej ścieżki: brakujące jawne zależności startowe 1 → 0. Nie sprawdzałem zawartości binarnej ani wykonania projektu."
 return msg,new,m
def handle(chat,goal):
 if not request(goal) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;k=None
 try:
  r=scan(chat,goal)
  if r is None:return HOLD
  answer,new,m=r
  if not allowed(goal):return answer+" Nie zapisałem pliku."
  old=read_bytes(w,"project.godot").decode("utf-8")
  k=w.propose_godot_start069(new,m,old)["proposal"];verify(chat,w.pending[k]);return answer+" Zatwierdź zapis."
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("godot_start069")
 if m is None:return
 try:r=scan(chat,m["goal"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[2]!=m or row.get("path")!="project.godot" or r[1]!=row.get("text"):raise ValueError(STALE)
