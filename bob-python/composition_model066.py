"""Constrained reusable composition patterns; not object-category templates."""
import base64,math,re
from natural_chat import fold
from relational_model065 import COLORS,SHAPES,formatted
from absolute_model064 import recipe,pack
from local_blender059 import prepare,current
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
ID=r"[a-z0-9_-]{1,25}"
LEAD=re.compile(r"(?:zrob|stworz|zbuduj|wymodeluj) (?:mi )?(?:wlasny )?model 3d z ukladu\s*:")
PART=re.compile(rf"({'|'.join(COLORS)}) ({'|'.join(SHAPES)}) ({ID}) ({N})\s*[x×]\s*({N})\s*[x×]\s*({N}) cm (.+)")
RELATIONS=[
 ("ground",re.compile(r"na ziemi")),
 ("raised",re.compile(rf"na wysokosci ({N}) cm")),
 ("top",re.compile(rf"na (?:srodku )?(?:czesci )?({ID})")),
 ("legs",re.compile(rf"pod czterema naroznikami (?:czesci )?({ID}) odsun ({N}) cm")),
 ("row",re.compile(rf"w rzedzie ([2-8]) na (?:czesci )?({ID}) wzdluz ([xy]) odstep ({N}) cm")),
 ("ring",re.compile(rf"w okregu ([3-8]) na (?:czesci )?({ID}) promien ({N}) cm")),
 ("pair",re.compile(rf"po dwoch stronach (?:czesci )?({ID}) wzdluz ([xy]) odsun ({N}) cm")),
 ("bridge",re.compile(rf"na obu (?:czesciach )?({ID})"))
]
HELP=("Zbuduj model 3D z układu: brązowa bryła blat 80x50x4 cm na wysokości 70 cm; czarna bryła noga 5x5x70 cm pod czterema narożnikami blat odsuń 3 cm; czerwony walec kubek 10x10x15 cm na środku blat. "
      "Możesz również opisać grupę: w rzędzie 3 na części blat wzdłuż X odstęp 20 cm albo w okręgu 6 na części blat promień 15 cm. Podaj wymiary, nazwę i kolor każdej grupy; maks. 12 końcowych brył.")
BAD="Nie utworzyłem modelu z układu. Sprawdź najwyżej 12 brył, nazwy, wymiary, miejsca na płaskiej prostokątnej podstawie, odstępy, brak przenikania i podparcie podwyższonej podstawy. Oryginały bez zmian."
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=LEAD.match(t)
 if not m:return None
 if len(t)>1600:return ()
 rows=t[m.end():].strip().split(";");out=[]
 for row in rows:
  p=PART.fullmatch(row.strip())
  if not p:return ()
  for kind,pat in RELATIONS:
   r=pat.fullmatch(p[7])
   if r:out.append((*p.groups()[:6],kind,r.groups()));break
  else:return ()
 return out

def layout_recipe(rows):
 if not 2<=len(rows)<=12:raise ValueError(BAD)
 placed={};groups=set();pairs={};absolute=[];root=None;root_supported=False
 def num(v):return float(v.replace(",","."))  # cm
 def place(name,shape,color,w,d,h,x,y,z):
  if name in placed or len(absolute)>=12 or (name in groups and name!=current_name):raise ValueError(BAD)
  # Quantize to 0.0001 cm for parity and conservative overlap validation.
  x,y,z=map(lambda v:float(formatted(v)),(x,y,z))
  placed[name]=(w,d,h,x,y,z,shape)
  absolute.append((shape,name,formatted(w),formatted(d),formatted(h),formatted(x),formatted(y),formatted(z),color))
 for color,shape,name,w,d,h,kind,args in rows:
  current_name=name
  W,D,H=map(num,(w,d,h));shape=SHAPES[shape];color=COLORS[color]
  if name in groups or name in placed or not all(1.5<=a<=400 for a in (W,D,H)):raise ValueError(BAD)
  groups.add(name)
  if kind in ("ground","raised"):
   if root is not None:raise ValueError(BAD)
   root=name;z=0 if kind=="ground" else num(args[0]);root_supported=z==0
   place(name,shape,color,W,D,H,0,0,z);continue
  if kind=="bridge":
   pair=args[0]
   if pair not in pairs or shape!="box":raise ValueError(BAD)
   left,right,base=pairs[pair];a,b,base=placed[left],placed[right],placed[base]
   # Both full rectangular top faces on the same height; bridge stays inside original support footprint.
   if abs(a[5]+a[2]-b[5]-b[2])>1e-7:raise ValueError(BAD)
   lx=min(a[3]-a[0]/2,b[3]-b[0]/2);hx=max(a[3]+a[0]/2,b[3]+b[0]/2)
   ly=min(a[4]-a[1]/2,b[4]-b[1]/2);hy=max(a[4]+a[1]/2,b[4]+b[1]/2)
   x,y=(lx+hx)/2,(ly+hy)/2
   if W<hx-lx-1e-8 or D<hy-ly-1e-8 or abs(x-base[3])+W/2>base[0]/2+1e-8 or abs(y-base[4])+D/2>base[1]/2+1e-8:raise ValueError(BAD)
   place(name,shape,color,W,D,H,x,y,a[5]+a[2]);continue
  parent=args[0] if kind in ("top","legs","pair") else args[1]
  if parent not in placed:raise ValueError(BAD)
  pw,pd,ph,px,py,pz,ps=placed[parent]
  if ps!="box":raise ValueError(BAD)
  def check_fit(x,y):
   if abs(x-px)+W/2>pw/2+1e-8 or abs(y-py)+D/2>pd/2+1e-8:raise ValueError(BAD)
  if kind=="top":
   check_fit(px,py);place(name,shape,color,W,D,H,px,py,pz+ph)
  elif kind=="legs":
   # Four independently positioned supports, exact flat top contact and ground.
   inset=num(args[1]);ox=pw/2-W/2-inset;oy=pd/2-D/2-inset
   if ox<=0 or oy<=0 or abs(H-pz)>1e-7 or parent!=root or shape not in ("box","walec"):raise ValueError(BAD)
   for k,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))):
    x,y=px+sx*ox,py+sy*oy;check_fit(x,y);place(name+"_"+str(k+1),shape,color,W,D,H,x,y,0)
   root_supported=True
  elif kind=="pair":
   axis=args[1];inset=num(args[2]);offset=(pw/2-W/2 if axis=="x" else pd/2-D/2)-inset
   if shape!="box" or axis not in ("x","y") or inset<0 or 2*offset<=(W if axis=="x" else D)+1e-8:raise ValueError(BAD)
   members=[]
   for k,sign in enumerate((-1,1)):
    x=px+(sign*offset if axis=="x" else 0);y=py+(sign*offset if axis=="y" else 0)
    check_fit(x,y);child=name+"_"+str(k+1);place(child,shape,color,W,D,H,x,y,pz+ph);members.append(child)
   pairs[name]=(*members,parent)
  elif kind in ("row","ring"):
   count=int(args[0]);pitch=num(args[-1])
   if not pitch>0:raise ValueError(BAD)
   for k in range(count):
    if kind=="row":off=(k-(count-1)/2)*pitch;x=px+(off if args[2]=="x" else 0);y=py+(off if args[2]=="y" else 0)
    else:a=2*math.pi*k/count;x=px+pitch*math.cos(a);y=py+pitch*math.sin(a)
    check_fit(x,y);place(name+"_"+str(k+1),shape,color,W,D,H,x,y,pz+ph)
  else:raise ValueError(BAD)
 if not root_supported:raise ValueError(BAD)
 r=recipe(absolute);r["name"]="model_z_ukladu"
 return r
def build(rows):return pack(layout_recipe(rows))
def handle(chat,rows):
 if not rows:return chat.result(HELP)
 try:
  r,png,archive,report=build(rows);anchor,_=prepare(chat,r)
  if not current(chat,anchor):return chat.result(BAD)
  return chat.result(f"Utworzyłem własny model z układu: {report['parts']} części, {report['triangles']} trójkątów. Grupy rozwinięte do osobnych brył; sprawdzone obwiednie, rozmieszczenie i kontakt podstawy. ZIP z GLB, podglądem i edytowalną receptą do Blendera. To szkic, nie ocena nośności.",anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError):return chat.result(BAD)
