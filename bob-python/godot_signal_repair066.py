"""Static local Godot signal callback repair; never run project scripts."""
import re,hashlib
from godot_connections060 import attrs,NODE,CONNECTION,methods,NAME
from godot_nodes057 import scene_nodes,PATH
from project_audit052 import safe_label
from program_adapters import safe_path
from asset_usage061 import inventory
from natural_chat import fold
from example_memory059 import digest
STALE="Scena, skrypty lub zakres projektu zmieniły się podczas kontroli. Ponów diagnozę sygnału."
HOLD="Nie potwierdziłem jednego bezpiecznego połączenia sygnału. Możliwe są inne błędy lub dziedziczenie. Niczego nie zmieniłem."
BASE={"Node","Node2D","Node3D","Control","CanvasLayer","Button","TextureButton","CheckButton","CheckBox","Timer","Panel","MarginContainer","VBoxContainer","HBoxContainer","Area2D","Area3D","CharacterBody2D","CharacterBody3D"}
BUTTON={"Button","TextureButton","CheckButton","CheckBox"}
def request(text):
 t=fold(text)
 return bool(re.search(r"\b(popraw|napraw|ogarnij|zaradz)\b",t) and re.search(r"\b(przycisk\w*|klik\w*|sygnal\w*|polacze\w*|timer\w*|czasomierz\w*|odlicz\w*)\b",t))
def relevant(text,signal,typ):
 t=fold(text)
 if re.search(r"\b(sygnal\w*|polacze\w*)\b",t):return True
 return (signal=="pressed" and typ in BUTTON and re.search(r"\b(przycisk\w*|klik\w*)\b",t)) or (signal=="timeout" and typ=="Timer" and re.search(r"\b(timer\w*|czasomierz\w*|odlicz\w*)\b",t))
def arity(s):
 if not s.strip():return 0
 p=[x.strip() for x in s.split(",")]
 if len(p)>8 or any(not re.fullmatch(NAME+r"(?:\s*:\s*"+NAME+r")?",x) for x in p):raise ValueError(HOLD)
 if len({x.split(":")[0].strip() for x in p})!=len(p):raise ValueError(HOLD)
 return len(p)
def declarations(source,typ):
 if typ not in BASE or methods(source) is None:raise ValueError(HOLD)
 ls=source.splitlines()
 e=[x for x in ls if re.match(r"^extends\b",x)]
 if len(e)!=1 or e[0].strip()!="extends "+typ or any(re.match(r"^class\s",x) for x in ls):raise ValueError(HOLD)
 f={};s={}
 for l in ls:
  if re.match(r"^func\s",l):
   m=re.fullmatch(r"func\s+("+NAME+r")\s*\(([^()]*)\)(?:\s*->\s*"+NAME+r")?\s*:\s*(?:#.*)?",l)
   if m:
    if m[1] in f:raise ValueError(HOLD)
    try:f[m[1]]=arity(m[2])
    except ValueError:f[m[1]]=None
  if re.match(r"^signal\s",l):
   m=re.fullmatch(r"signal\s+("+NAME+r")(?:\(([^()]*)\))?\s*(?:#.*)?",l)
   if not m or m[1] in s:raise ValueError(HOLD)
   s[m[1]]=arity(m[2] or "")
 return methods(source),f,s
def snake(name):
 return re.sub(r"([a-z0-9])([A-Z])",r"\1_\2",re.sub(r"([A-Z]+)([A-Z][a-z])",r"\1_\2",name)).replace("-","_").lower()
def distance(a,b):
 if max(len(a),len(b))>100:return 99
 p=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  q=[i]
  for j,y in enumerate(b,1):q.append(min(p[j]+1,q[-1]+1,p[j-1]+(x!=y)))
  p=q
 return p[-1]
def inspect(scene,sources,text):
 known,partial=scene_nodes(scene)
 if partial:raise ValueError(HOLD)
 nodes={};refs={};attached={};connections=[];current=None
 for i,l in enumerate(scene.splitlines()[1:],1):
  s=l.strip()
  if s.startswith("["):
   current=None
   if s.startswith("[ext_resource "):
    a=attrs(s)
    if a.get("type")=="Script":
     if "uid" in a or a.get("id") in refs or not a.get("path","").startswith("res://"):raise ValueError(HOLD)
     refs[a["id"]]=a["path"][6:]
   elif s.startswith("[node "):
    a=attrs(s);parent=a.get("parent");name=a["name"]
    current="." if parent is None else name if parent=="." else parent+"/"+name
    nodes[current]=(name,a["type"])
   elif s.startswith("[connection "):
    if not CONNECTION.fullmatch(s):raise ValueError(HOLD)
    a=attrs(s)
    if set(a)!={"signal","from","to","method"}:raise ValueError(HOLD)
    connections.append((i,a))
  elif current is not None and re.match(r"^script\s*=",s):
   m=re.fullmatch(r'script\s*=\s*ExtResource\("([^"\\]+)"\)',s)
   if not m or current in attached:raise ValueError(HOLD)
   attached[current]=m[1]
 out=[];seen=set()
 def script(node):
  p=refs.get(attached.get(node))
  if not p or not p.endswith(".gd") or p not in sources:raise ValueError(HOLD)
  return p,declarations(sources[p],nodes[node][1])
 for i,a in connections:
  src,target,signal,old=(a[k] for k in ("from","to","signal","method"))
  if src not in nodes or target not in nodes:raise ValueError(HOLD)
  typ=nodes[src][1]
  if not relevant(text,signal,typ):continue
  key=(src,signal,target)
  if key in seen:raise ValueError(HOLD)
  seen.add(key)
  p,(names,funcs,_)=script(target)
  if old in names:continue
  if typ in BUTTON and signal=="pressed" or typ=="Timer" and signal=="timeout":n=0
  else:
   _,(_,_,signals)=script(src)
   if signal not in signals:raise ValueError(HOLD)
   n=signals[signal]
  new="_on_"+snake(nodes[src][0])+"_"+signal
  if funcs.get(new)!=n or not 1<=distance(old,new)<=2 or not old.startswith("_on_"):raise ValueError(HOLD)
  rows=scene.splitlines(keepends=True)
  token='method="'+old+'"'
  if rows[i].count(token)!=1:raise ValueError(HOLD)
  rows[i]=rows[i].replace(token,'method="'+new+'"')
  out.append((i,p,signal,src,old,new,"".join(rows)))
 return out
def read_bytes(w,p):
 with safe_path(w.root,p,{".tscn",".gd",".godot"}).open("rb") as f:b=f.read(80001)
 if len(b)>80000:raise ValueError(HOLD)
 if b"-----BEGIN " in b and b"PRIVATE KEY-----" in b:raise ValueError(HOLD)
 return b
def listing_for(w):
 safe_path(w.root,"project.godot",{".godot"})
 paths,limited=inventory(w.root)
 return sorted(p for p in paths if p.endswith((".tscn",".gd")))+["project.godot"],limited
def scan(chat,text):
 w=chat.s.w
 try:listing=listing_for(w)
 except (OSError,ValueError):return None
 project=chat.project_key();selected,limited=listing
 if limited or len(selected)>48:return None
 sources={};marks={};total=0
 for p in selected:
  b=read_bytes(w,p);total+=len(b)
  if total>2_000_000:return None
  sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
 results=[];uncertain=False
 if request(text):
  for p,scene in sources.items():
   if not p.endswith(".tscn") or "[connection " not in scene:continue
   try:results.extend((p,r) for r in inspect(scene,sources,text))
   except (ValueError,KeyError):uncertain=True
 if not results and not uncertain:
  import missing_signal_goal068,mouse_filter_goal069
  missing=missing_signal_goal068.inspect(sources,text) if missing_signal_goal068.request(text) else None
  mouse=mouse_filter_goal069.inspect(sources,text) if mouse_filter_goal069.request(text) else None
  if missing is not None and mouse is not None:return HOLD,None,None,None
  found=missing if missing is not None else mouse
  if found is None:return None
  if project!=chat.project_key() or listing!=listing_for(w) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
  message,p,candidate=found
  if candidate is None:return message,None,None,None
  return message,p,candidate,{"kind":"missing_signal068" if missing is not None else "mouse_filter069","project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"path":p,"new":digest(candidate)}
 if project!=chat.project_key() or listing!=listing_for(w) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
 if uncertain or len(results)!=1:return HOLD,None,None,None
 p,(i,target,signal,src,old,new,candidate)=results[0]
 if inspect(candidate,sources,text):return HOLD,None,None,None
 message=f"Znalazłem przerwane połączenie {src}.{signal} w {safe_label(p)}:{i+1}: {old}. W {safe_label(target)} jest dokładnie pasująca metoda {new} z właściwą liczbą argumentów. Przygotowałem zmianę wyłącznie nazwy metody w scenie. Kontrola statyczna, nie test silnika. Zatwierdź zapis."
 return message,p,candidate,{"project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"path":p,"new":digest(candidate)}
def handle(chat,text):
 import missing_signal_goal068,mouse_filter_goal069
 if not (request(text) or missing_signal_goal068.request(text) or mouse_filter_goal069.request(text)) or chat.s.w.pending or chat.s.w.groups:return None
 found=None;k=None;w=chat.s.w
 try:
  found=scan(chat,text)
  if found is None:return None
  answer,p,new,marker=found
  if new is None:return answer
  missing=marker.get("kind") in ("missing_signal068","mouse_filter069")
  if missing:
   from coding_goal_host068 import authority
   if not authority(text,"diagnosis"):return answer+" Tylko sprawdziłem; nie zapisałem pliku."
  old=read_bytes(w,p).decode("utf-8")
  k=w.propose_scene_signal(p,new,marker,old)["proposal"]
  if scan(chat,text)!=found:raise RuntimeError(STALE)
  w.pending[k].update(exact_old=digest(old),signal_repair066=marker)
  return answer+(" Zatwierdź zmianę odbioru kliknięcia." if marker.get("kind")=="mouse_filter069" else " Zatwierdź jedno połączenie." if missing else "")
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD if found else None
def verify(chat,row):
 m=row.get("signal_repair066")
 if m is None:return
 try:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[3]!=m or r[1]!=row.get("path") or r[2]!=row.get("text"):raise ValueError(STALE)
