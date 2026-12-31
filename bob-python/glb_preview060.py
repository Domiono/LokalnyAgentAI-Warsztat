"""Bounded local geometry preview of selected GLB triangles; no textures or animation."""
import re,math,base64,struct,zlib
from array import array
from natural_chat import fold
from material_jobs import png_bytes
import glb_scene060
N=256
MAX_PIXELS=12000000
BG=(28,34,41)
BAD="Nie przygotowałem podglądu. Wymagany statyczny GLB z osadzoną geometrią trójkątów, bez skinningu, morphów i kompresji geometrii; limit 20 tys. trójkątów oraz budżet renderowania."
def request(text):
 m=re.fullmatch(r'(?iu)(?:pokaż|pokaz|wyświetl|wyswietl)\s+(?:(kolorowy|teksturowany)\s+)?(?:podgląd|podglad|model)\s+(?:modelu\s+)?GLB\s+(?:w|z)\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)(?:\s+(z przodu|z boku|z tyłu|z tylu|z góry|z gory))?[?!]?',text.strip())
 if not m:return None
 return m[2],{"z przodu":"front","z boku":"side","z tylu":"back","z gory":"top"}.get(fold(m[3] or ""),"iso"),bool(m[1])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(x):
 n=math.sqrt(dot(x,x))
 return tuple(v/n for v in x) if n>1e-14 else (0,0,0)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def view_axes(view):
 z=norm({"front":(0,0,1),"side":(1,0,0),"back":(0,0,-1),"top":(0,1,0),"iso":(1.7,1.15,2.4)}[view])
 up=(0,0,-1) if view=="top" else (0,1,0)
 x=norm(cross(up,z));y=cross(z,x);return x,y,z
def raster(triangles,view,surfaces=None,shared_span=None):
 if surfaces is not None and len(surfaces)!=len(triangles):raise ValueError(BAD)
 from glb_basecolor060 import color
 if not 1<=len(triangles)<=20000:raise ValueError(BAD)
 rx,ry,rz=view_axes(view)
 projected=[tuple((dot(p,rx),-dot(p,ry),dot(p,rz)) for p in t) for t in triangles]
 xs=[p[0] for t in projected for p in t];ys=[p[1] for t in projected for p in t]
 xmin,xmax,ymin,ymax=min(xs),max(xs),min(ys),max(ys)
 span=max(xmax-xmin,ymax-ymin)
 if shared_span is not None:span=max(span,shared_span)
 if not math.isfinite(span) or span<1e-12:raise ValueError(BAD)
 scale=(N-32)/span;cx=(xmin+xmax)/2;cy=(ymin+ymax)/2
 depth=array("d",[-math.inf])*(N*N);rgb=bytearray(bytes(BG)*(N*N));budget=drawn=0
 light=norm((-.4,.65,1))
 def edge(a,b,x,y):return (b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0])
 for j,(world,pts) in enumerate(zip(triangles,projected)):
  a,b,c=[((p[0]-cx)*scale+N/2,(p[1]-cy)*scale+N/2,p[2]) for p in pts]
  area=edge(a,b,c[0],c[1])
  if abs(area)<1e-8:continue
  x0=max(0,math.floor(min(a[0],b[0],c[0])));x1=min(N-1,math.ceil(max(a[0],b[0],c[0])))
  y0=max(0,math.floor(min(a[1],b[1],c[1])));y1=min(N-1,math.ceil(max(a[1],b[1],c[1])))
  budget+=(x1-x0+1)*(y1-y0+1)
  if budget>MAX_PIXELS:raise ValueError(BAD)
  normal=norm(cross(sub(world[1],world[0]),sub(world[2],world[0])))
  if dot(normal,rz)<0:normal=tuple(-i for i in normal)
  l=.35+.65*max(0,dot((dot(normal,rx),dot(normal,ry),dot(normal,rz)),light))
  col=bytes(round(v*l) for v in (186,210,226))
  for y in range(y0,y1+1):
   for x in range(x0,x1+1):
    u=edge(b,c,x+.5,y+.5)/area;v=edge(c,a,x+.5,y+.5)/area;w=1-u-v
    if min(u,v,w)<-1e-9:continue
    z=u*a[2]+v*b[2]+w*c[2];i=y*N+x
    if z>depth[i]:
     depth[i]=z;rgb[3*i:3*i+3]=col if surfaces is None else color(surfaces[j],u,v,w,l);drawn+=1
 if not drawn:raise ValueError(BAD)
 # Depth discontinuities reveal overlapping flat surfaces in orthographic views.
 # Compare world depth against two projected pixels; never invent hidden edges.
 threshold=2/scale
 for y in range(1,N-1):
  for x in range(1,N-1):
   i=y*N+x;z=depth[i]
   if math.isfinite(z) and any(math.isfinite(depth[j]) and z-depth[j]>threshold for j in (i-1,i+1,i-N,i+N)):
    rgb[3*i:3*i+3]=bytes(round(c*.66) for c in rgb[3*i:3*i+3])
 return png_bytes(N,N,rgb,3)
def handle(chat,cmd):
 path,view,colored=cmd
 from glb_basecolor060 import BAD as COLOR_BAD
 try:
  triangles=[];surfaces=[] if colored else None;glb_scene060.run(chat.s.w,path,triangles,surfaces)
  preview=raster(triangles,view,surfaces)
  label={"iso":"ukośny","front":"z przodu","back":"z tyłu","side":"z boku","top":"z góry"}[view]
  desc="Kolor z baseColorFactor i osadzonych PNG, uproszczone oświetlenie i najbliższa próbka UV; bez pełnego PBR i animacji." if colored else "Uproszczone cieniowanie bez tekstur, materiałów i animacji."
  return chat.result(f"Podgląd rzeczywistej geometrii GLB: {len(triangles)} trójkątów, widok {label}. {desc} Oryginał bez zmian.",anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(preview).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,struct.error,zlib.error):return chat.result(COLOR_BAD if colored else BAD)
