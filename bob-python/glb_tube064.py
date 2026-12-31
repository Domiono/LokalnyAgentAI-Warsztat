"""Model-free hollow mitered pipe along bounded orthogonal X/Z path."""
import base64,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem rury. Podaj 2–10 punktów X/Z w cm, odcinki prostopadłe, promień 1–30 cm, ściankę 0,2–10 cm; każdy odcinek co najmniej cztery promienie, bez nakładania."
LEAD="zbuduj rure po trasie:"
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 m=re.fullmatch(r"(.{5,350}) cm promien ("+N+r") cm scianka ("+N+r") cm",t[len(LEAD):].strip())
 if not m:return ()
 def cm(x):return round(float(x.replace(",","."))*100)
 rows=m[1].split(";");pts=[]
 for row in rows:
  p=re.fullmatch(r"(-?"+N+r")\s*/\s*(-?"+N+r")",row.strip())
  if not p:return ()
  pts.append(tuple(cm(x) for x in p.groups()))
 return pts,cm(m[2]),cm(m[3])
def geometry(cmd):
 if not cmd:raise ValueError(BAD)
 pts,R,W=cmd
 if not (2<=len(pts)<=10 and len(set(pts))==len(pts) and 100<=R<=3000 and 20<=W<=1000 and R-W>=50):raise ValueError(BAD)
 if any(abs(x)+R>40000 for p in pts for x in p):raise ValueError(BAD)
 dirs=[];rects=[];length=0
 for a,b in zip(pts,pts[1:]):
  dx,dz=b[0]-a[0],b[1]-a[1];L=abs(dx)+abs(dz)
  if (dx==0)==(dz==0) or L<4*R:raise ValueError(BAD)
  d=(dx//L,dz//L)
  if dirs and sum(x*y for x,y in zip(d,dirs[-1]))!=0:raise ValueError(BAD)
  rect=(min(a[0],b[0])-R,max(a[0],b[0])+R,min(a[1],b[1])-R,max(a[1],b[1])+R)
  if any(min(rect[1],r[1])>=max(rect[0],r[0]) and min(rect[3],r[3])>=max(rect[2],r[2]) for r in rects[:-1]):raise ValueError(BAD)
  rects.append(rect);dirs.append(d);length+=L
 rings=[];S=16
 for i,(x,z) in enumerate(pts):
  if i==0:dx,dz=dirs[0]
  elif i==len(pts)-1:dx,dz=dirs[-1]
  else:dx,dz=dirs[i-1][0]+dirs[i][0],dirs[i-1][1]+dirs[i][1]
  rings.append([[( (x-dz*r*math.cos(2*math.pi*j/S))/10000,(R+r*math.sin(2*math.pi*j/S))/10000,(z+dx*r*math.cos(2*math.pi*j/S))/10000) for j in range(S)] for r in (R,R-W)])
 return rings,length
def build(cmd):
 rings,length=geometry(cmd);pts,R,W=cmd;S=16
 triangles=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,uv):
  n=norm(cross(sub(b,a),sub(c,a)))
  if not any(n):raise ValueError(BAD)
  actual=[]
  for p,t in zip((a,b,c),uv):
   f=struct.unpack("<3f",struct.pack("<3f",*p));actual.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,*t))
  triangles.append(actual)
 def quad(a,b,c,d,reverse=False,u0=0,u1=1,v0=0,v1=1):
  uv=((u0,v0),(u0,v1),(u1,v1),(u1,v0));p=(a,b,c,d)
  for inds in ((0,1,2),(0,2,3)):
   if reverse:inds=tuple(reversed(inds))
   tri(*(p[i] for i in inds),[uv[i] for i in inds])
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  for j in range(S):
   n=(j+1)%S
   for inner in (0,1):quad(a[inner][j],b[inner][j],b[inner][n],a[inner][n],bool(inner),j/S,(j+1)/S,k/(len(rings)-1),(k+1)/(len(rings)-1))
 for end,i in ((False,0),(True,len(rings)-1)):
  a=rings[i]
  for j in range(S):
   n=(j+1)%S;quad(a[0][j],a[0][n],a[1][n],a[1][j],end)
 N=len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":N*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob hollow miter tube"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"rura"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=64*len(pts) or abs(m["lo"][1])>1e-6 or abs(m["dims"][1]-2*R/10000)>1e-6:raise ValueError(BAD)
 png=raster(triangles,"iso");r={"path_cm":[[x/100,z/100] for x,z in pts],"radius_cm":R/100,"wall_cm":W/100,"length_cm":length/100,"triangles":N,"sectors":S,"open_ends":True,"dimensions_m":m["dims"]}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return b.getvalue(),png,r
def answer(r):return f"Utworzyłem pustą rurę po własnej trasie: {len(r['path_cm'])-1} odcinki, {r['triangles']} trójkątów, ścianka {r['wall_cm']:.2f} cm. Otwarte końce, ostre złącza pod kątem prostym, rzeczywisty GLB i podgląd w ZIP. Nie sprawdzałem przepływu ani fizyki."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
