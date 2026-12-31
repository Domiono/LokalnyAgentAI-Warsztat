"""Rectangular through-hole on one named box of the current original local assembly."""
import base64,hashlib,re,struct,zipfile
from natural_chat import fold
from local_blender059 import current,revision
from sketch_parts060 import bounds
from part_edit067 import EPS
from union_model069 import convert
from natural_composition066 import N,ALIASES
BAD="Nie wyciąłem otworu. Potrzebuję bieżącego własnego modelu z połączonych prostokątnych brył o jednym materiale, dokładnych wymiarów i położenia prostokątnego otworu przez grubość wskazanej części. Otwór musi omijać krawędzie i wszystkie podpory. Oryginał zachowany."
P=re.compile(rf"wytnij (?:w czesci |w )([a-z0-9_-]{{1,32}}) prostokatny otwor (?:o wymiarach )?({N})\s*(?:x|×|na)\s*({N}) cm (na srodku|({N}) cm (w prawo|w lewo|do przodu|do tylu) od srodka),? przez cala grubosc")
def need(b):
 if not b:raise ValueError(BAD)
def cm(x):return float(x.replace(",","."))/100
def request(text):
 m=P.fullmatch(" ".join(fold(text).split()).rstrip(" .!?"))
 if not m:return None
 axis,offset=0,0.
 if m[5]:
  axis,sign={"w prawo":(0,1),"w lewo":(0,-1),"do przodu":(1,-1),"do tylu":(1,1)}[m[6]];offset=cm(m[5])*sign
 return m[1],cm(m[2]),cm(m[3]),axis,offset
def plan(r,ops,expected,area,cmd):
 name,w,d,axis,offset=cmd;parts=r["parts"];need(len(parts)<=6 and .015<=w<=4 and .015<=d<=4)
 names={p["name"]:i for i,p in enumerate(parts)}
 i=names.get(name,names.get({**ALIASES,"desce":"deska","plycie":"plyta"}.get(name)))
 need(i is not None);p=parts[i];b=bounds(p);center=p["position"][:2];center[axis]+=offset;h=p["size"][2]
 lo=[center[0]-w/2,center[1]-d/2,b[2][0]];hi=[center[0]+w/2,center[1]+d/2,b[2][1]]
 need(all(lo[k]-b[k][0]>=.015-EPS and b[k][1]-hi[k]>=.015-EPS for k in (0,1)))
 for j,q in enumerate(parts):
  if i==j:continue
  qb=bounds(q)
  if min(hi[2],qb[2][1])-max(lo[2],qb[2][0])<-EPS:continue
  # Treat just-touching contacts on upper/lower surfaces as obstructions too;
  # require 1.5cm clearance from projected rectangular support footprint.
  need(any(hi[k]+.015<=qb[k][0]+EPS or lo[k]-.015>=qb[k][1]-EPS for k in (0,1)))
 a=[round(v*10000) for v in lo];z=[round(v*10000) for v in hi];need(all(abs(x/10000-v)<EPS for x,v in zip(a,lo)) and all(abs(x/10000-v)<EPS for x,v in zip(z,hi)))
 removed=w*d*h;newarea=area-2*w*d+2*(w+d)*h;need(removed>0 and expected>removed and newarea>0)
 return ops+[("cut",a,[v-u for u,v in zip(a,z)])],expected-removed,newarea,{"target":p["name"],"width_m":w,"depth_m":d,"thickness_m":h,"center_m":center,"removed_volume_m3":removed,"clearance_m":.015,"through":True}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  archive,png,r=convert(draft["recipe"],lambda s,o,v,area:plan(s,o,v,area,cmd));e=r["cut"]
  return chat.result(f"Wyciąłem prostokątny otwór {e['width_m']*100:.2f} × {e['depth_m']*100:.2f} cm przez całą grubość części {e['target']}. Ubytek objętości {e['removed_volume_m3']:.6f} m³. Sprawdziłem rzeczywistą szczelność powierzchni wokół otworu, zachowanie podpór i wspólny materiał; UV wyliczone na nowo. ZIP zawiera nową bryłę GLB i podgląd geometrii. Oryginał bez zmian; to nie ocena nośności.",anchor={"kind":"local_chat_history","cut_model069":{"source_revision":prior,"artifact_sha256":hashlib.sha256(archive).hexdigest(),"model_invoked":False}},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
