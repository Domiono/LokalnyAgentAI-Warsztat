"""Symmetric horizontal footprint edit with explicit support edge anchors."""
import base64,copy,re
from natural_chat import fold
from creative_recipe import validate_recipe
from part_edit067 import graph,EPS
from sketch_parts060 import bounds
from absolute_model064 import pack
from local_blender059 import current,prepare,revision
from scene_goal_facts068 import verification
BAD="Nie zmieniłem obrysu części. Potrzebuję bieżącego własnego modelu z płaskimi podporami na podłodze, jednoznacznego wymiaru i zgody na zachowanie odstępów podpór od krawędzi. Nie zgaduję kontaktów i nie zmieniam oryginału."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
P=re.compile(rf"(?:zmien|ustaw) (szerokosc|glebokosc|wymiary) (?:czesci |elementu )?([a-z0-9_-]{{1,32}}) (?:na|do) {N}(?:\s*(?:x|×|na)\s*{N})? cm(?:,? i|,)? (?:dopasuj (?:wszystkie )?(?:podpory|nogi|wsporniki),? )?zachowaj (?:odstepy|odleglosci) (?:podpor|nog|wspornikow) od krawedzi")
from lift_support069 import need
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=P.fullmatch(t)
 if not m:return None
 return m[1],m[2],float(m[3].replace(",", "."))/100,float(m[4].replace(",", "."))/100 if m[4] else None
def revise(source,cmd):
 r=validate_recipe(source);old=copy.deepcopy(r);parts=r["parts"]
 need(r["name"] in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") and 2<=len(parts)<=12)
 mode,name,v,w=cmd
 need((mode=="wymiary")== (w is not None))
 aliases={"blatu":"blat","polki":"polka","platformy":"platforma","podstawy":"podstawa","podestu":"podest","plyty":"plyta","deski":"deska","belki":"belka"}
 i=next((k for k,p in enumerate(parts) if p["name"]==name),None)
 if i is None:name=aliases.get(name,name);i=next((k for k,p in enumerate(parts) if p["name"]==name),None)
 need(i is not None and parts[i]["shape"]=="box")
 edges=graph(r);parents={j for j,k in edges if k==i};need(bool(parents))
 need(all(j not in parents or k==i for j,k in edges))
 need(all(k not in parents for j,k in edges))
 axes={0:v,1:w} if mode=="wymiary" else {0 if mode=="szerokosc" else 1:v}
 p=parts[i];ob=bounds(p);proof=[]
 need(all(.015<=x<=4 for x in axes.values()) and any(abs(p["size"][k]-x)>EPS for k,x in axes.items()))
 for axis,new in axes.items():
  delta=new-p["size"][axis];p["size"][axis]=new
  for j in sorted(parents):
   s=parts[j];b=bounds(s);lo=b[axis][0]-ob[axis][0];hi=ob[axis][1]-b[axis][1]
   need(abs(b[2][0])<EPS and lo>=-EPS and hi>=-EPS)
   if abs(delta)<=EPS:continue
   if abs(lo-hi)<=EPS:
    # Preserve both equal setbacks by resizing only a box; do not guess cylinder aspect.
    need(s["shape"]=="box" and .015<=s["size"][axis]+delta<=4);s["size"][axis]+=delta;kind="span"
   elif lo<hi:s["position"][axis]-=delta/2;kind="low"
   else:s["position"][axis]+=delta/2;kind="high"
   proof.append((s["name"],axis,kind,lo,hi))
 r=validate_recipe(r);need(graph(r)==edges and r["materials"]==old["materials"])
 nb=bounds(r["parts"][i]);after={x["name"]:x for x in r["parts"]}
 for n,k,kind,lo,hi in proof:
  b=bounds(after[n]);left=b[k][0]-nb[k][0];right=nb[k][1]-b[k][1]
  need(left>=-EPS and right>=-EPS)
  need((kind=="high" or abs(left-lo)<EPS) and (kind=="low" or abs(right-hi)<EPS))
 for j,(a,b) in enumerate(zip(old["parts"],r["parts"])):
  for k in ("name","shape","material","rotation","bevel"):need(a[k]==b[k])
  for k in range(3):
   if k not in axes:need(a["size"][k]==b["size"][k] and a["position"][k]==b["position"][k])
  if j not in parents and j!=i:need(a==b)
  if j==i:need(a["position"]==b["position"] and all(abs(b["size"][k]-v)<EPS for k,v in axes.items()))
 return r,{"target":name,"old_size_m":old["parts"][i]["size"],"new_size_m":r["parts"][i]["size"],"supports":sorted(parts[j]["name"] for j in parents),"edges":proof}
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None;need(draft is not None);prior=revision(a);need(prior is not None)
  r,e=revise(draft["recipe"],cmd);r,png,archive,report=pack(r);proof=verification("A",archive,r)
  anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior;need(current(chat,anchor) is not None)
  anchor["footprint069"]={**e,"source_revision":prior,"artifact_sha256":proof["artifact_sha256"],"model_invoked":False}
  x,y,z=e["new_size_m"]
  return chat.result(f"Zmieniłem obrys części {e['target']} na {x*100:.2f} × {y*100:.2f} cm. Dopasowałem {len(e['supports'])} podpór, zachowując wskazane odstępy od krawędzi. Wszystkie wysokości, materiały i kontakty zachowane. Sprawdziłem rzeczywisty GLB; oryginał bez zmian. To kontrola geometrii, nie ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError):return chat.result(BAD)
