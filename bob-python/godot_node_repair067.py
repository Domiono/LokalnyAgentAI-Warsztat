"""Static root-attached Godot node path repair, no project execution."""
import re,hashlib
from natural_chat import fold
from godot_nodes057 import scene_nodes,PATH
from godot_connections060 import attrs,NODE
from godot_signal_repair066 import listing_for,read_bytes,distance,BASE
from project_audit052 import safe_label
from example_memory059 import digest
import negative_lesson065 as negative
HOLD="Nie potwierdziłem jednej bezpiecznej ścieżki węzła. Scena lub powiązanie skryptu może być niepełne. Niczego nie zmieniłem."
STALE="Scena, skrypty lub zakres projektu zmieniły się podczas kontroli ścieżki. Ponów diagnozę."
PAT=re.compile(r'^\s*(?:(?:@onready\s+)?var\s+[A-Za-z_]\w*(?:\s*:\s*[A-Za-z_]\w*)?\s*=\s*|return\s+)(?:get_node\(\s*"('+PATH+r')"\s*\)|\$([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*))\s*(?:#.*)?$')
def request(text):
 t=fold(text)
 return bool(re.search(r"\b(napraw|popraw|ogarnij|zaradz)\b",t) and (re.search(r"\b(wezel|wezla|wezly|wezlow|wezlem|wezl\w*|get_node)\b",t) or "godot" in t and re.search(r"\bnode\w*\b",t)))
def root_script(scene):
 known,partial=scene_nodes(scene)
 refs={};allrefs=[];root=None;current=False;script=None;assignments=[]
 for l in scene.splitlines()[1:]:
  s=l.strip()
  if s.startswith("["):
   current=False
   if s.startswith("[ext_resource "):
    a=attrs(s)
    if a.get("type")=="Script":
     if not a.get("path","").startswith("res://") or "id" not in a or a["id"] in refs:raise ValueError(HOLD)
     p=a["path"][6:];allrefs.append(p);refs[a["id"]]=(p,"uid" in a)
   elif s.startswith("[node ") and NODE.fullmatch(s):
    a=attrs(s)
    if "parent" not in a:
     if root is not None:raise ValueError(HOLD)
     root=a.get("type");current=True
  elif re.match(r"^script\s*=",s):
   m=re.fullmatch(r'script\s*=\s*ExtResource\("([^"\\]+)"\)',s)
   if not m:raise ValueError(HOLD)
   assignments.append(m[1])
   if current:
    if script is not None:raise ValueError(HOLD)
    script=m[1]
 if script is not None:
  if script not in refs or refs[script][1] or partial or assignments.count(script)!=1:raise ValueError(HOLD)
  return known,root,refs[script][0],allrefs
 return known,root,None,allrefs
def inspect(source,typ,known):
 if typ not in BASE or len(source.splitlines())>5000 or '"""' in source or "'''" in source:raise ValueError(HOLD)
 if [x.strip() for x in source.splitlines() if re.match(r"^extends\b",x)]!=["extends "+typ]:raise ValueError(HOLD)
 if re.search(r"(?m)^class\s|\b(?:add_child|remove_child|reparent|set_name|queue_free)\s*\(|\bname\s*=",source):raise ValueError(HOLD)
 rows=source.splitlines(keepends=True);hits=[]
 for i,row in enumerate(rows):
  m=PAT.fullmatch(row.rstrip("\r\n"))
  if not m:continue
  ix=1 if m[1] else 2;old=m[ix]
  if old in known:continue
  prefix,_,last=old.rpartition("/")
  candidates=[p for p in known if p.rpartition("/")[0]==prefix and len(last)>=4 and 1<=distance(last,p.rpartition("/")[2])<=2]
  if len(candidates)!=1:raise ValueError(HOLD)
  new=candidates[0]
  if ix==2 and not re.fullmatch(r"[A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*",new):raise ValueError(HOLD)
  copy=rows[:];copy[i]=row[:m.start(ix)]+new+row[m.end(ix):]
  hits.append((i+1,old,new,"".join(copy)))
 return hits
def scan(chat,text):
 w=chat.s.w
 try:listing=listing_for(w)
 except (OSError,ValueError):return None
 project=chat.project_key();paths,limited=listing
 if limited or len(paths)>48:return None
 sources={};marks={};size=0
 for p in paths:
  b=read_bytes(w,p);size+=len(b)
  if size>2_000_000:return None
  sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
 results=[];refs=[];roots=[];uncertain=False
 for p,s in sources.items():
  if not p.endswith(".tscn"):continue
  try:
   known,typ,script,allrefs=root_script(s)
   refs.extend(allrefs)
   if script:
    if script not in sources:raise ValueError(HOLD)
    roots.append((p,known,typ,script))
  except (ValueError,KeyError):uncertain=True
 for p,known,typ,script in roots:
  try:
   hits=inspect(sources[script],typ,known)
   if hits and refs.count(script)!=1:raise ValueError(HOLD)
   results.extend((p,script,known,typ,r) for r in hits)
  except ValueError:uncertain=True
 if not results and not uncertain:return None
 if project!=chat.project_key() or listing!=listing_for(w) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
 if uncertain or len(results)!=1:return HOLD,None,None,None
 scene,p,known,typ,(line,old,new,candidate)=results[0]
 if inspect(candidate,typ,known):return HOLD,None,None,None
 answer=f"Znalazłem brakującą statyczną ścieżkę węzła {old} w {safe_label(p)}:{line}. Skrypt jest przypisany do korzenia sceny {safe_label(scene)}; jedyna podobna ścieżka w tym samym rodzicu to {new}. Przygotowałem zmianę jednego literału. Kontrola statyczna, nie test silnika. Zatwierdź zapis."
 return answer,p,candidate,{"project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"path":p,"new":digest(candidate)}
def handle(chat,text):
 if not request(text) or chat.s.w.pending or chat.s.w.groups:return None
 w=chat.s.w;found=None;k=None
 try:
  found=scan(chat,text)
  if found is None:return HOLD
  answer,p,new,marker=found
  if new is None:return answer
  old=read_bytes(w,p).decode("utf-8")
  if negative.blocked(chat,marker["project"],p,old,new):return negative.BLOCK
  k=w.propose(p,new,expected=digest(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,text)!=found:raise RuntimeError(STALE)
  if negative.blocked(chat,marker["project"],p,old,new):w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=digest(old),node_repair067=marker)
  return answer
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return negative.UNAVAILABLE
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (OSError,ValueError,KeyError,TypeError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 m=row.get("node_repair067")
 if m is None:return
 try:
  if m.get("kind")=="animation_name068":
   import animation_name_goal068
   r=animation_name_goal068.scan(chat,m["task"])
  else:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
 if negative.blocked(chat,m["project"],r[1],read_bytes(chat.s.w,r[1]).decode("utf-8"),r[2]):raise ValueError(negative.BLOCK)
