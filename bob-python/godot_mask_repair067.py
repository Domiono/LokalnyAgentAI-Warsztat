"""Reviewed one-bit repair of an explicit collision pair; no scene execution."""
import re
from natural_chat import fold
from godot_nodes057 import scene_nodes
from godot_connections060 import attrs
from godot_masks059 import report as masks
from godot_collisions059 import report as shapes
from godot_signal_repair066 import read_bytes
from example_memory059 import digest
STALE="Scena lub zakres projektu zmienił się podczas kontroli masek kolizji. Ponów diagnozę."
BAD="Nie potwierdziłem jednej bezpiecznej zmiany maski. Wymagam dwóch jawnych ciał, aktywnych kształtów i pojedynczego bitu warstwy podłoża. Bez zmian."
BUSY="Najpierw zatwierdź lub odrzuć oczekującą poprawkę."
NAME=r"[A-Za-z_][A-Za-z0-9_-]{0,63}"
def request(text):
 m=re.fullmatch(r"(?iu)(?:napraw\s+kolizj[ęe]\s+("+NAME+r")\s+(?:z|i)\s+("+NAME+r")|("+NAME+r")\s+przenika\s+przez\s+("+NAME+r"))\s+w\s+scenie\s+([A-Za-z0-9_./-]{1,160}\.tscn)(?:\s*[-–—,]?\s*(?:napraw|popraw))?[.!?]?",text.strip())
 return (m[1] or m[3],m[2] or m[4],m[5]) if m else None
def need(ok):
 if not ok:raise ValueError(BAD)
def inspect(source,a,b):
 known,partial=scene_nodes(source);need(not partial and a!=b)
 rows=source.splitlines(keepends=True);nodes={};resources={};current=None
 for i,l in enumerate(rows[1:],1):
  s=l.strip()
  if not s or s.startswith(";"):continue
  if s.startswith("["):
   current=None
   if s.startswith("[sub_resource "):
    d=attrs(s);need(set(d)=={"type","id"} and d["id"] not in resources);resources[d["id"]]=d["type"]
   elif s.startswith("[node "):
    d=attrs(s);parent=d.get("parent");path="." if parent is None else d["name"] if parent=="." else parent+"/"+d["name"]
    need(path not in nodes);current={"type":d["type"],"parent":parent,"name":d["name"],"props":{}};nodes[path]=current
   else:raise ValueError(BAD) # No external resources, scripts, connections, inherited scenes.
  elif current is not None:
   m=re.fullmatch(r"([A-Za-z_][A-Za-z0-9_/]*)\s*=\s*(.+)",s);need(m and m[1] not in current["props"] and m[1]!="script");current["props"][m[1]]=(i,m[2])
 def body(n):
  found=[(p,x) for p,x in nodes.items() if x["name"]==n]
  need(len(found)==1);p,x=found[0];need(x["parent"]=="." and p==n)
  return x
 x,y=body(a),body(b);dim=x["type"][-2:];need(dim in ("2D","3D") and x["type"]=="CharacterBody"+dim and y["type"]=="StaticBody"+dim)
 def literal(node,key):
  i,s=node["props"].get(key,(-1,""));need(i>=0 and re.fullmatch(r"[0-9]{1,10}",s) and int(s)<=0xffffffff);return i,int(s)
 need(nodes["."]["type"]=="Node"+dim and all(v["type"] in ("Node"+dim,"MeshInstance3D","Sprite2D","CollisionShape"+dim) or v is x or v is y for v in nodes.values()))
 _,layer_a=literal(x,"collision_layer");i,mask=literal(x,"collision_mask");_,layer=literal(y,"collision_layer");_,ymask=literal(y,"collision_mask")
 need(layer>0 and layer&(layer-1)==0 and not mask&layer and layer_a>0)
 for n in (a,b):
  children=[v for v in nodes.values() if v["parent"]==n and v["type"]=="CollisionShape"+dim]
  need(len(children)==1)
  props=children[0]["props"];need(props.get("disabled",(0,"false"))[1]=="false")
  v=props.get("shape",(0,""))[1];m=re.fullmatch(r'SubResource\("([A-Za-z0-9_.-]+)"\)',v)
  need(m and resources.get(m[1],"").endswith("Shape"+dim))
 # Reuse existing audits to confirm literal mask and configured shape declarations.
 need("brak wspólnych bitów" in masks(source,a,b));need("niepotwierdzone 0" in shapes(source))
 replacement=mask|layer
 m=re.fullmatch(r"(\s*collision_mask\s*=\s*)([0-9]+)([ \t]*\r?\n?)",rows[i]);need(m and int(m[2])==mask)
 rows[i]=m[1]+str(replacement)+m[3]
 return "".join(rows),mask,replacement,layer,i+1
def scan(chat,text):
 a,b,path=request(text) or (None,None,None);need(path is not None)
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();need(not inv["truncated"])
 # .tscn outside generic writable inventory; selected scene is explicitly checked.
 raw=read_bytes(w,path);source=raw.decode("utf8");new,old,target,layer,line=inspect(source,a,b)
 need(project==chat.project_key() and inv==w.list_inventory() and raw==read_bytes(w,path))
 answer=f"Potwierdziłem brak bitu warstwy {layer} w masce kolizji {a} względem {b}. W {path}:{line} proponuję maskę {old} → {target}, zachowując istniejące bity. Oba ciała mają jawne aktywne kształty. To kontrola statyczna, nie test fizyki gry. Zatwierdź zapis."
 return answer,path,new,{"project":project,"task":text,"inventory":digest(str(inv)),"path":path,"new":digest(new),"source":digest(source)}
def handle(chat,text):
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,path,new,marker=scan(chat,text);old=read_bytes(w,path).decode("utf8")
  k=w.propose_scene_signal(path,new,marker,old)["proposal"]
  w.pending[k]["mask_repair067"]=w.pending[k].pop("signal_repair066")
  if scan(chat,text)!=(answer,path,new,marker):raise RuntimeError(STALE)
  return answer
 except (ValueError,OSError,KeyError,TypeError,UnicodeError,RuntimeError):
  if k:w.pending.pop(k,None)
  return BAD
def verify(chat,row):
 m=row.get("mask_repair067")
 if m is None:return
 try:r=scan(chat,m["task"])
 except Exception as e:raise ValueError(STALE) from e
 if r[1]!=row.get("path") or r[2]!=row.get("text") or r[3]!=m:raise ValueError(STALE)
