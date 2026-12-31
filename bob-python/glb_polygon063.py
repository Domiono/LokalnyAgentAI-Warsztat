"""Model-free extrusion of a simple user polygon, exact input coordinates; concave allowed."""
import base64,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem bryły z obrysu. Podaj wysokość 1–400 cm i 3–20 różnych punktów X/Z (cm), bez przecinania krawędzi, powtórzeń i współliniowości kolejnych punktów."
LEAD="wytlocz obrys:"
def cm(s):return int(round(float(s.replace(",","."))*100))
def request(t):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 m=re.fullmatch(r"(.{5,350})\s+cm\s+wysokosc\s+([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*cm",t[len(LEAD):].strip())
 if not m:return ()
 rows=m[1].split(";")
 if not 3<=len(rows)<=20:return ()
 points=[]
 for row in rows:
  p=re.fullmatch(r"(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*/\s*(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)",row.strip())
  if not p:return ()
  points.append(tuple(cm(x) for x in p.groups()))
 return points,cm(m[2])
def orient(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
def on(a,b,c):return orient(a,b,c)==0 and min(a[0],b[0])<=c[0]<=max(a[0],b[0]) and min(a[1],b[1])<=c[1]<=max(a[1],b[1])
def intersects(a,b,c,d):
 return (orient(a,b,c)*orient(a,b,d)<0 and orient(c,d,a)*orient(c,d,b)<0) or on(a,b,c) or on(a,b,d) or on(c,d,a) or on(c,d,b)
def triangulate(points):
 n=len(points)
 if not 3<=n<=20 or len(set(points))!=n or any(abs(v)>40000 for p in points for v in p):raise ValueError(BAD)
 for i in range(n):
  a,b=points[i],points[(i+1)%n]
  if orient(points[i-1],a,b)==0:raise ValueError(BAD)
  for j in range(i+2,n):
   if i==0 and j==n-1:continue
   if intersects(a,b,points[j],points[(j+1)%n]):raise ValueError(BAD)
 area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))
 if not area:raise ValueError(BAD)
 if area<0:points=list(reversed(points));area=-area
 left=list(range(n));faces=[]
 while len(left)>3:
  for i,b in enumerate(left):
   a=left[i-1];c=left[(i+1)%len(left)]
   if orient(points[a],points[b],points[c])<=0:continue
   if any(min(orient(points[a],points[b],points[j]),orient(points[b],points[c],points[j]),orient(points[c],points[a],points[j]))>=0 for j in left if j not in (a,b,c)):continue
   faces.append((a,b,c));left.pop(i);break
  else:raise ValueError(BAD)
 faces.append(tuple(left))
 if sum(orient(points[a],points[b],points[c]) for a,b,c in faces)!=area:raise ValueError(BAD)
 return points,faces,area
def build(cmd):
 if not cmd:raise ValueError(BAD)
 points,height=cmd
 if not 100<=height<=40000:raise ValueError(BAD)
 points,faces,area=triangulate(points)
 H=height/10000.;base=[(x/10000.,0,z/10000.) for x,z in points];top=[(x,H,z) for x,_,z in base]
 lo=[min(p[i] for p in base) for i in range(3)];hi=[max(p[i] for p in top) for i in range(3)]
 def uv(p):return ((p[0]-lo[0])/(hi[0]-lo[0]),(p[2]-lo[2])/(hi[2]-lo[2]))
 triangles=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,u):
  n=norm(cross(sub(b,a),sub(c,a)))
  if not any(n):raise ValueError(BAD)
  pts=[]
  for p,t in zip((a,b,c),u):
   f=struct.unpack("<3f",struct.pack("<3f",*p));pts.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,*t))
  triangles.append(pts)
 for a,b,c in faces:
  tri(base[a],base[b],base[c],[uv(base[i]) for i in (a,b,c)])
  tri(top[a],top[c],top[b],[uv(top[i]) for i in (a,c,b)])
 for i in range(len(points)):
  j=(i+1)%len(points)
  tri(base[i],top[i],top[j],[(0,0),(0,1),(1,1)])
  tri(base[i],top[j],base[j],[(0,0),(1,1),(1,0)])
 count=len(triangles)*3
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))]
 acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob polygon extrusion"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"obrys"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=4*len(points)-4 or abs(m["dims"][1]-H)>1e-6 or abs(m["lo"][1])>1e-8:raise ValueError(BAD)
 png=raster(triangles,"iso")
 report={"outline_cm":[[x/100,z/100] for x,z in points],"height_cm":height/100,"area_m2":area/2e8,"triangles":len(triangles),"dimensions_m":m["dims"],"min_y_m":m["lo"][1],"solid_capped":True}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):
 x,h,z=r["dimensions_m"]
 return f"Wytłoczyłem własny obrys: {len(r['outline_cm'])} punktów, {r['triangles']} trójkątów, pole podstawy {r['area_m2']:.3f} m², wysokość {h*100:.1f} cm. Zamknięta bryła także dla wklęsłego obrysu, bez otworów. Rzeczywisty GLB i uproszczony podgląd w ZIP."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd)
  from profile_revision063 import anchor
  return chat.result(answer(r),anchor=anchor("polygon",cmd[0],cmd[1]),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
