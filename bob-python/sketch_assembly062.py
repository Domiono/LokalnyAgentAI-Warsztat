"""One local, atomic multi-part sketch, with explicit relative placement."""
import re
from natural_chat import fold
from sketch_parts060 import PART,NUM,SHAPES,build as first
from sketch_clone061 import flat,check_placement,DIRECTIONS
from creative_recipe import validate_recipe
from local_blender059 import prepare,current
from sketch_renderer059 import render
from sketch_preview059 import present
LEAD="zbuduj szkic 3d z bryl:"
BASE=re.compile(PART)
ADD=re.compile(PART+r" na czesci ([a-z0-9_-]{1,36})(?: "+NUM+r"\s*(mm|cm|m) (w prawo|w lewo|do przodu|do tylu))?")
HELP="Podaj 2–8 brył. Np. „Zbuduj szkic 3D z brył: box podstawa 30x20x2 cm; walec słupek 3x3x15 cm na części podstawa 5 cm w lewo”."
BAD="Nie utworzyłem szkicu: sprawdź nazwy, wymiary, podparcie i odstępy. Żadna część nie została zapisana."
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 if len(t)>1000:return ()
 rows=t[len(LEAD):].strip().split(";")
 if not 2<=len(rows)<=8:return ()
 out=[]
 for i,row in enumerate(rows):
  m=(ADD if i else BASE).fullmatch(row.strip())
  if not m:return ()
  out.append(m.groups())
 return out
def measure(x,u):return float(x.replace(",",".")) / {"mm":1000,"cm":100,"m":1}[u]
def build(rows):
 if not rows:raise ValueError(BAD)
 result=first(("new",*rows[0]))
 for shape,name,w,d,h,unit,parent,offset,ou,direction in rows[1:]:
  size=[measure(v,unit) for v in (w,d,h)]
  if not all(.015<=v<=4 for v in size):raise ValueError(BAD)
  parts=result["parts"]
  if any(p["name"].casefold()==name for p in parts):raise ValueError(BAD)
  base=next((p for p in parts if p["name"]==parent),None)
  if base is None or not flat(base):raise ValueError(BAD)
  x,y,z=base["position"];z+=(base["size"][2]+size[2])/2
  if offset:
   d=measure(offset,ou)
   if not .001<=d<=4:raise ValueError(BAD)
   dx,dy=DIRECTIONS[direction];x+=d*dx;y+=d*dy
  p={"name":name,"shape":SHAPES[shape],"position":[x,y,z],"size":size,"rotation":[0.,0.,0.],"material":base["material"],"bevel":0.}
  check_placement(p,[base]);check_placement(p,parts)
  parts.append(p);result=validate_recipe(result)
 return result
def handle(chat,rows):
 if not rows:return chat.result(HELP)
 try:
  recipe=build(rows);png=render(recipe,"studio")
  anchor,_=prepare(chat,recipe)
  if not current(chat,anchor):return chat.result(BAD)
  return present(chat,"Zbudowałem cały szkic w jednym kroku. Części: "+", ".join(p["name"] for p in recipe["parts"])+". Przybliżony podgląd brył; możesz dalej edytować każdą część.",anchor,png)
 except (ValueError,TypeError,KeyError,OSError):return chat.result(BAD)
