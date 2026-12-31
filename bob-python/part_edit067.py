"""Model-free named component revisions with checked geometric contact invariants."""
import base64,copy,re
from natural_chat import fold
from creative_recipe import validate_recipe
from absolute_model064 import pack
from local_blender059 import current,prepare,revision
from sketch_parts060 import bounds

BAD="Nie zmieniłem części modelu. Wskaż nazwę części w aktualnym własnym modelu 3D z opisu lub układu. Sprawdzam kontakty płaskich brył, wymiary i przenikanie; nie zmieniam podpory, jeśli spowoduje to utratę kontaktu innej części. Oryginał bez zmian."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
SIZE=re.compile(rf"(?:zmien|ustaw) (szerokosc|glebokosc|wysokosc) (?:czesci|elementu) ([a-z0-9_-]{{1,32}}) na {N} cm")
MOVE=re.compile(rf"przesun (?:czesc|element) ([a-z0-9_-]{{1,32}}) o {N} cm (w prawo|w lewo|do przodu|do tylu)")
EPS=1e-7
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 m=SIZE.fullmatch(t)
 if m:return ("size",m[2],("szerokosc","glebokosc","wysokosc").index(m[1]),float(m[3].replace(",","."))/100)
 m=MOVE.fullmatch(t)
 if m:
  axis,sign={"w prawo":(0,1),"w lewo":(0,-1),"do przodu":(1,-1),"do tylu":(1,1)}[m[3]]
  return ("move",m[1],axis,sign*float(m[2].replace(",","."))/100)
 return None
def graph(r):
 b=[bounds(p) for p in r["parts"]];ps=r["parts"]
 edges=set()
 def contains(x,y):return all(x[i][0]<=y[i][0]+EPS and x[i][1]>=y[i][1]-EPS for i in (0,1))
 for i,x in enumerate(b):
  p=ps[i]
  if any(abs(v)>EPS for v in p["rotation"]) or p["bevel"]!=0 or p["shape"] not in ("box","cylinder") or not all(.015<=v<=4 for v in p["size"]) or x[2][0]<-EPS or x[2][1]>4+EPS or any(abs(v)>4+EPS for q in x[:2] for v in q):raise ValueError(BAD)
  for j,y in enumerate(b):
   if j==i:continue
   if all(min(q[1],s[1])-max(q[0],s[0])>EPS for q,s in zip(x,y)):raise ValueError(BAD)
   if abs(x[2][1]-y[2][0])>EPS or any(min(x[k][1],y[k][1])-max(x[k][0],y[k][0])<=EPS for k in (0,1)):continue
   # Only certify a fully contained flat contact, not arbitrary edge touches.
   if not (p["shape"]=="box" and contains(x,y) or ps[j]["shape"]=="box" and contains(y,x)):raise ValueError(BAD)
   edges.add((i,j))
 for j,x in enumerate(b):
  if x[2][0]>EPS and not any(k==j for _,k in edges):raise ValueError(BAD)
 return edges
def revise(source,cmd):
 r=validate_recipe(source)
 if r["name"] not in ("model_z_opisu","model_z_ukladu","wlasny_model_wymiarowy","wlasny_szkic") or not 1<=len(r["parts"])<=12:raise ValueError(BAD)
 old=copy.deepcopy(r);parts=r["parts"];mode,name,axis,v=cmd
 i=next((k for k,p in enumerate(parts) if p["name"]==name),None)
 if i is None:raise ValueError(BAD)
 contacts=graph(r);desc={i}
 while True:
  expanded=desc|{j for k,j in contacts if k in desc}
  if expanded==desc:break
  desc=expanded
 p=parts[i];delta=v-p["size"][axis] if mode=="size" else v
 if abs(delta)<=EPS or abs(delta)>4 or mode=="size" and not .015<=v<=4:raise ValueError(BAD)
 if mode=="size":
  if p["shape"]=="cylinder" and axis!=2:raise ValueError(BAD)
  p["size"][axis]=v
  if axis==2:p["position"][2]+=delta/2
  else:desc={i}
 if mode=="move" or axis==2:
  for j in desc:
   if j!=i or mode=="move":parts[j]["position"][axis]+=delta
 r=validate_recipe(r)
 if graph(r)!=contacts or r["materials"]!=old["materials"]:raise ValueError(BAD)
 moved=sorted(parts[j]["name"] for j in desc if j!=i)
 return r,moved
def handle(chat,text,cmd,a):
 chat.add("user",text)
 try:
  draft=current(chat,a) if isinstance(a,dict) and a.get("kind")=="local_blender" else None
  if not draft:raise ValueError(BAD)
  prior=revision(a)
  if not prior:raise ValueError(BAD)
  r,moved=revise(draft["recipe"],cmd);r,png,archive,report=pack(r);anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior
  if not current(chat,anchor):raise ValueError(BAD)
  msg=f"Zmieniłem część {cmd[1]}. Zachowałem materiały i pierwotne kontakty płaskich części; {len(moved)} części zależnych przesunąłem razem z nią."
  return chat.result(msg+" Rzeczywisty GLB i edytowalna recepta w ZIP. To sprawdzenie geometrii, nie ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
