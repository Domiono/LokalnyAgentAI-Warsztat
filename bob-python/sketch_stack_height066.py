"""One reversible stack-height edit with strict unique contact graph."""
import base64,math,re
from copy import deepcopy
from natural_chat import fold
from creative_recipe import validate_recipe
from sketch_parts060 import bounds,NUM
from sketch_preview059 import latest,EMPTY,INVALID
from local_blender059 import current,prepare,revision
from absolute_model064 import pack
EPS=1e-8
BAD="Nie zmieniłem wysokości stosu. Wymagam nierotowanych brył, jednoznacznego pełnego podparcia, wolnego miejsca i wysokości 1,5–400 cm. Poprzedni szkic bez zmian."
HELP="Wpisz np. „Zmień wysokość części kolumna szkicu 3D na 45 cm wraz z podpartymi częściami”."
PAT=re.compile(r"(?:zmien|ustaw) wysokosc czesci ([a-z0-9_-]{1,36}) (?:ostatniego )?szkicu 3d na "+NUM+r"\s*(mm|cm|m) wraz z podpartymi czesciami")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=PAT.fullmatch(t)
 if m:return m.groups()
 if t.startswith(("zmien wysokosc czesci","ustaw wysokosc czesci")) and "wraz z podpartymi" in t:return ()
 return None
def overlap(a,b):return min(a[1],b[1])-max(a[0],b[0])
def graph(parts):
 if any(any(abs(v)>EPS for v in p["rotation"]) or p["bevel"]>EPS for p in parts):raise ValueError(BAD)
 bb=[bounds(p) for p in parts];parents={}
 for i,(p,b) in enumerate(zip(parts,bb)):
  if b[2][0]<-EPS or max(abs(v) for row in b for v in row)>4+EPS:raise ValueError(BAD)
  for j,q in enumerate(bb):
   if j<i and all(overlap(a,v)>EPS for a,v in zip(b,q)):raise ValueError(BAD)
  if abs(b[2][0])<=EPS:parents[i]=None;continue
  contacts=[j for j,q in enumerate(bb) if i!=j and abs(b[2][0]-q[2][1])<=EPS and overlap(b[0],q[0])>EPS and overlap(b[1],q[1])>EPS]
  if len(contacts)!=1:raise ValueError(BAD)
  j=contacts[0];q=parts[j];base=bb[j]
  if q["shape"] not in ("box","cylinder"):raise ValueError(BAD)
  if q["shape"]=="box":
   if any(b[k][0]<base[k][0]-EPS or b[k][1]>base[k][1]+EPS for k in (0,1)):raise ValueError(BAD)
  else:
   dx=max(abs(b[0][0]-q["position"][0]),abs(b[0][1]-q["position"][0]))/(q["size"][0]/2)
   dy=max(abs(b[1][0]-q["position"][1]),abs(b[1][1]-q["position"][1]))/(q["size"][1]/2)
   if dx*dx+dy*dy>1+EPS:raise ValueError(BAD)
  parents[i]=j
 return parents
def resized(source,name,height):
 r=deepcopy(validate_recipe(source));parts=r["parts"]
 if not isinstance(height,(float,int)) or not math.isfinite(height) or not .015<=height<=4:raise ValueError(BAD)
 hits=[i for i,p in enumerate(parts) if p["name"].casefold()==name.casefold()]
 if len(hits)!=1:raise ValueError(BAD)
 i=hits[0];p=parts[i]
 if p["shape"] not in ("box","cylinder"):raise ValueError(BAD)
 delta=height-p["size"][2]
 if abs(delta)<=EPS:raise ValueError(BAD)
 old=graph(parts);moved={i}
 while True:
  extra={j for j,k in old.items() if k in moved}
  if extra<=moved:break
  moved|=extra
 if len(moved)<2:raise ValueError(BAD) # existing single-part editor handles this
 p["size"][2]=height;p["position"][2]+=delta/2
 for j in moved-{i}:parts[j]["position"][2]+=delta
 if graph(parts)!=old:raise ValueError(BAD)
 return validate_recipe(r),len(moved)-1
def difference(before,after):
 from sketch_edit059 import _same,centimetres
 if before["name"]!=after["name"] or not _same(before["materials"],after["materials"]) or len(before["parts"])!=len(after["parts"]):return None
 hits=[i for i,(p,q) in enumerate(zip(before["parts"],after["parts"])) if not _same(p["size"],q["size"])]
 if len(hits)!=1:return None
 i=hits[0];p,q=before["parts"][i],after["parts"][i]
 try:
  r,n=resized(before,p["name"],q["size"][2])
  if _same(r,after):return f"Zmieniono wysokość części {p['name']} z {centimetres(p['size'][2])} na {centimetres(q['size'][2])} cm i przesunięto {n} podpartych części."
 except (ValueError,TypeError,KeyError):pass
 return None
def handle(chat,cmd):
 if not cmd:return chat.result(HELP)
 a=latest(chat.db)
 if a is None:return chat.result(EMPTY)
 d=current(chat,a);prior=revision(a)
 if not d or not prior:return chat.result(INVALID)
 try:
  name,n,unit=cmd;h=float(n.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[unit]
  after,count=resized(d["recipe"],name,h);r,png,archive,report=pack(after);anchor,_=prepare(chat,r);anchor["previous_sketch"]=prior
  if not current(chat,anchor):return chat.result(INVALID)
  return chat.result(f"Zmieniłem wysokość części {name} i przesunąłem {count} podpartych części zachowując ich geometryczny kontakt. Inne części i poprzedni szkic bez zmian. Nowy GLB i edytowalna recepta w ZIP; nie jest to sprawdzenie nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
