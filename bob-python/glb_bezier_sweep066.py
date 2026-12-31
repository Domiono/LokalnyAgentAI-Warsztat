"""Model-free smooth swept solid on a user-defined spatial cubic Bézier curve."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem zakrzywionej bryły. Podaj cztery punkty kontrolne X/Y/Z w cm, promień 1–30 cm, gładką trasę bez ciasnych skrętów i zbliżeń do siebie. W glTF Y to góra."
LEAD="zbuduj bryle po krzywej:"
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
S=16;SEG=32
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 if len(t)>400:return ()
 m=re.fullmatch(rf"(.+) cm promien ({N}) cm",t[len(LEAD):].strip())
 if not m:return ()
 p=[]
 for row in m[1].split(";"):
  r=re.fullmatch(rf"\s*(-?{N})\s*/\s*(-?{N})\s*/\s*(-?{N})\s*",row)
  if not r:return ()
  p.append([float(v.replace(",","."))/100 for v in r.groups()])
 return p,float(m[2].replace(",","."))/100
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def length(p):return math.sqrt(dot(p,p))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def mul(a,x):return tuple(v*x for v in a)
def unit(v):
 n=length(v)
 if n<1e-10:raise ValueError(BAD)
 return mul(v,1/n)
def build(cmd):
 if len(cmd)!=2:raise ValueError(BAD)
 p,R=cmd
 if len(p)!=4 or not .01<=R<=.3 or any(abs(v)+R>4 for a in p for v in a):raise ValueError(BAD)
 centers=[];tangents=[];arc=[0.]
 for i in range(SEG+1):
  u=i/SEG;v=1-u
  c=tuple(v*v*v*p[0][j]+3*v*v*u*p[1][j]+3*v*u*u*p[2][j]+u*u*u*p[3][j] for j in range(3))
  tangent=unit(tuple(3*v*v*(p[1][j]-p[0][j])+6*v*u*(p[2][j]-p[1][j])+3*u*u*(p[3][j]-p[2][j]) for j in range(3)))
  if centers:
   d=length(sub(c,centers[-1]));a=max(-1,min(1,dot(tangent,tangents[-1])));s=math.sqrt(max(0,(1-a)/2))
   if d<1e-5 or a<.8 or (s>1e-9 and d/(2*s)<2*R):raise ValueError(BAD)
   arc.append(arc[-1]+d)
  centers.append(c);tangents.append(tangent)
 if arc[-1]<4*R:raise ValueError(BAD)
 for i,c in enumerate(centers):
  for j in range(i):
   if arc[i]-arc[j]>4*R and length(sub(c,centers[j]))<2.2*R:raise ValueError(BAD)
 axis=min(((1,0,0),(0,1,0),(0,0,1)),key=lambda a:abs(dot(a,tangents[0])))
 n=unit(cross(tangents[0],axis));rings=[]
 for c,t in zip(centers,tangents):
  n=unit(sub(n,mul(t,dot(n,t))));b=unit(cross(t,n))
  rings.append([add(c,add(mul(n,R*math.cos(2*math.pi*j/S)),mul(b,R*math.sin(2*math.pi*j/S)))) for j in range(S)])
 tris=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,uv):
  n=unit(cross(sub(b,a),sub(c,a)));pts=[]
  for p,t in zip((a,b,c),uv):
   f=struct.unpack("<3f",struct.pack("<3f",*p));pts.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,*t))
  tris.append(pts)
 for i in range(SEG):
  a,b=rings[i:i+2];v0,v1=arc[i]/arc[-1],arc[i+1]/arc[-1]
  for j in range(S):
   k=(j+1)%S;u0=j/S;u1=(j+1)/S
   tri(a[j],a[k],b[k],[(u0,v0),(u1,v0),(u1,v1)]);tri(a[j],b[k],b[j],[(u0,v0),(u1,v1),(u0,v1)])
 for i in (0,SEG):
  def uv(j):return (.5+.5*math.cos(2*math.pi*j/S),.5+.5*math.sin(2*math.pi*j/S))
  for j in range(S):
   k=(j+1)%S;a,b=(k,j) if i==0 else (j,k);tri(centers[i],rings[i][a],rings[i][b],[(.5,.5),uv(a),uv(b)])
 edges=collections.Counter();vol=0
 for a,b,c in tris:
  vol+=dot(a,cross(b,c))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 if vol<=1e-12 or any(v!=1 or edges[b,a]!=1 for (a,b),v in edges.items()):raise ValueError(BAD)
 count=len(tris)*3
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob cubic Bezier sweep"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_krzywa"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"sweep","pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=2*S*(SEG+1):raise ValueError(BAD)
 png=raster(tris,"iso");r={"control_points_m":p,"radius_m":R,"segments":SEG,"sectors":S,"sampled_length_m":arc[-1],"triangles":len(tris),"edge_pairs":len(edges)//2,"signed_volume_m3":vol,"dimensions_m":m["dims"],"closed_geometric_edge_manifold":True,"notes":"Cubic Bezier sampled for smooth centerline; transported circular frame and caps, flat normals/UV. Conservative sampled clearance/curvature checks, not continuous intersection or mechanical strength proof."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return b.getvalue(),png,r
def answer(r):return f"Utworzyłem zakrzywioną bryłę po przestrzennej krzywej Béziera: przybliżona długość {r['sampled_length_m']*100:.1f} cm, promień {r['radius_m']*100:g} cm, {r['triangles']} trójkątów. Zamknięte końce i sprawdzone pary krawędzi. GLB z UV i podglądem; sprawdzenie prześwitu dotyczy próbkowanej krzywej, nie całej fizyki."
def handle(chat,cmd):
 try:
  a,png,r=build(cmd);return chat.result(answer(r),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
