"""Model-free spatial composition of original primitive meshes from Polish relative instructions."""
import base64,re
from natural_chat import fold
from absolute_model064 import recipe,pack
from local_blender059 import prepare,current
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
ID=r"[a-z0-9_-]{1,32}"
COLORS={"bialy":"e8e8e8","biala":"e8e8e8","czarny":"171717","czarna":"171717","szary":"808080","szara":"808080","czerwony":"bb3030","czerwona":"bb3030","niebieski":"285bb8","niebieska":"285bb8","zielony":"327d44","zielona":"327d44","brazowy":"784c29","brazowa":"784c29","zolty":"dbb52c","zolta":"dbb52c"}
SHAPES={"bryla":"box","prostopadloscian":"box","box":"box","walec":"walec","kula":"kula","stozek":"stozek"}
LEAD=re.compile(r"(?:zrob|stworz|zbuduj|wymodeluj) (?:mi )?(?:wlasny )?model 3d z czesci\s*:")
PART=re.compile(rf"({'|'.join(COLORS)}) ({'|'.join(SHAPES)}) ({ID}) ({N})\s*[x×]\s*({N})\s*[x×]\s*({N}) cm (na ziemi|na srodku|na|obok z lewej strony|obok z prawej strony|przed|za)(?: (?:czesci )?({ID}))?")
HELP=("Opisz 2–12 części w kolejności, np. Zbuduj model 3D z części: niebieska bryła podstawa 50x40x5 cm na ziemi; czerwony walec kolumna 20x20x35 cm na środku części podstawa; żółta kula ozdoba 15x15x15 cm na części kolumna. Możesz użyć 'obok z lewej strony', 'obok z prawej strony', 'przed', 'za' i nazwy już opisanej części. Nie potrzebujesz współrzędnych.")
BAD="Nie utworzyłem szkicu: sprawdź nazwy, wymiary, położenie względem wcześniej nazwanych części oraz brak nakładania. Oryginały bez zmian."
def request(text):
 if not isinstance(text,str):return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 m=LEAD.match(t)
 if not m:return None
 if len(t)>1800:return ()
 rows=t[m.end():].strip().split(";")
 if not 2<=len(rows)<=12:return ()
 out=[]
 for row in rows:
  p=PART.fullmatch(row.strip())
  if not p:return ()
  out.append(p.groups())
 return out
def formatted(v):
 # Inputs are limited to centimetres with two decimals; half widths may have 3 decimals.
 return f"{v:.4f}".rstrip("0").rstrip(".") or "0"
def build(rows):
 if not 2<=len(rows)<=12:raise ValueError(BAD)
 placed={};absolute=[]
 for i,(color,shape,name,w,d,h,relation,parent) in enumerate(rows):
  W,D,H=map(lambda x:float(x.replace(",",".")),(w,d,h))
  if name in placed or not all(1.5<=v<=400 for v in (W,D,H)):raise ValueError(BAD)
  if relation=="na ziemi":
   if parent or i!=0:raise ValueError(BAD)
   x=y=z=0.
  else:
   if not parent or parent not in placed:raise ValueError(BAD)
   pw,pd,ph,px,py,pz,ps=placed[parent]
   x,y,z=px,py,pz
   if relation.startswith("na"):
    if W>pw or D>pd or ps not in ("box","walec"):raise ValueError(BAD)
    z+=ph
   elif pz!=0:raise ValueError(BAD)
   elif relation=="obok z lewej strony":x-=(W+pw)/2
   elif relation=="obok z prawej strony":x+=(W+pw)/2
   elif relation=="przed":y-=(D+pd)/2
   elif relation=="za":y+=(D+pd)/2
   else:raise ValueError(BAD)
  placed[name]=(W,D,H,x,y,z,SHAPES[shape])
  absolute.append((SHAPES[shape],name,w,d,h,formatted(x),formatted(y),formatted(z),COLORS[color]))
 r=recipe(absolute);r["name"]="model_z_relacji"
 return pack(r)
def handle(chat,rows):
 if not rows:return chat.result(HELP)
 try:
  r,png,archive,report=build(rows)
  anchor,_=prepare(chat,r)
  if not current(chat,anchor):return chat.result(BAD)
  w,h,d=report["dimensions_m"]
  return chat.result(f"Utworzyłem własny szkic z {report['parts']} części, z położenia opisanego względem innych części. Wymiary {w*100:.1f} × {d*100:.1f} × {h*100:.1f} cm. Rzeczywisty GLB i podgląd; osobne bryły, bez oceny nośności i fotorealizmu.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
