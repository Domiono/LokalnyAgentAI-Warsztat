"""Generate solid rectangular wall with bounded user-defined through openings."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem ściany. Podaj wymiary w cm (szer. × wys. × gr.), 1–8 nieprzecinających się otworów x/y/szer./wys. od lewego dolnego rogu; drzwi mogą zaczynać się od y=0, inne krawędzie zostaw co najmniej 2 cm."
LEAD="zbuduj sciane z otworami:"
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 if len(t)>500:return ()
 m=re.fullmatch(rf"({N})\s*[x×]\s*({N})\s*[x×]\s*({N}) cm otwory: (.+) cm",t[len(LEAD):].strip())
 if not m:return ()
 def num(s):return round(float(s.replace(",","."))*100)
 dim=tuple(map(num,m.groups()[:3]));out=[]
 for row in m[4].split(";"):
  r=re.fullmatch(rf"\s*({N})\s*/\s*({N})\s*/\s*({N})\s*/\s*({N})\s*",row)
  if not r:return ()
  out.append(tuple(map(num,r.groups())))
 return dim,out
def build(cmd):
 if len(cmd)!=2:raise ValueError(BAD)
 (W,H,T),holes=cmd
 if not (2000<=W<=80000 and 2000<=H<=60000 and 200<=T<=10000 and 1<=len(holes)<=8):raise ValueError(BAD)
 for i,(x,y,w,h) in enumerate(holes):
  if not (x>=200 and (y==0 or y>=200) and w>=200 and h>=200 and x+w<=W-200 and y+h<=H-200):raise ValueError(BAD)
  for a,b,c,d in holes[:i]:
   if min(a+c,x+w)+200>max(a,x) and min(b+d,y+h)+200>max(b,y):raise ValueError(BAD)
 xs=sorted({0,W}|{v for x,y,w,h in holes for v in (x,x+w)})
 ys=sorted({0,H}|{v for x,y,w,h in holes for v in (y,y+h)})
 cells={(i,j) for i in range(len(xs)-1) for j in range(len(ys)-1) if not any(x<=xs[i] and xs[i+1]<=x+w and y<=ys[j] and ys[j+1]<=y+h for x,y,w,h in holes)}
 tris=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def p(x,y,z):return ((x-W/2)/10000,y/10000,z*T/20000)
 def quad(points):
  n=norm(cross(sub(points[1],points[0]),sub(points[2],points[0])))
  uv=[((v[2]*10000/T+.5) if abs(n[0])>.5 else (v[0]*10000+W/2)/W,(v[2]*10000/T+.5) if abs(n[1])>.5 else v[1]*10000/H) for v in points]
  for inds in ((0,1,2),(0,2,3)):
   a,b,c=[points[i] for i in inds];n=norm(cross(sub(b,a),sub(c,a)));assert any(n)
   actual=[]
   for i in inds:
    f=struct.unpack("<3f",struct.pack("<3f",*points[i]));actual.append(f)
    for k in range(3):low[k]=min(low[k],f[k]);high[k]=max(high[k],f[k])
    buf.extend(struct.pack("<8f",*f,*n,*uv[i]))
   tris.append(actual)
 for i,j in sorted(cells):
  l,r=xs[i:i+2];b,t=ys[j:j+2]
  quad([p(l,b,1),p(r,b,1),p(r,t,1),p(l,t,1)])
  quad([p(r,b,-1),p(l,b,-1),p(l,t,-1),p(r,t,-1)])
  if (i-1,j) not in cells:quad([p(l,b,-1),p(l,b,1),p(l,t,1),p(l,t,-1)])
  if (i+1,j) not in cells:quad([p(r,b,1),p(r,b,-1),p(r,t,-1),p(r,t,1)])
  if (i,j-1) not in cells:quad([p(l,b,-1),p(r,b,-1),p(r,b,1),p(l,b,1)])
  if (i,j+1) not in cells:quad([p(l,t,1),p(r,t,1),p(r,t,-1),p(l,t,-1)])
 edges=collections.Counter();vol=0
 for a,b,c in tris:
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 expect=(W*H-sum(w*h for x,y,w,h in holes))*T/1e12
 if not math.isclose(vol,expect,rel_tol=1e-6,abs_tol=1e-8) or any(v!=1 or edges[b,a]!=1 for (a,b),v in edges.items()):raise ValueError(BAD)
 N=len(tris);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":N*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob wall with arbitrary rectangular openings"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"sciana_z_otworami"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"wall","pbrMetallicRoughness":{"baseColorFactor":[.5,.45,.4,1],"roughnessFactor":.85,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=N or any(abs(a-b)>1e-6 for a,b in zip(m["dims"],(W/10000,H/10000,T/10000))):raise ValueError(BAD)
 png=raster(tris,"iso");report={"wall_cm":[v/100 for v in (W,H,T)],"openings_cm":[[v/100 for v in hole] for hole in holes],"triangles":N,"volume_m3":vol,"edge_pairs":len(edges)//2,"closed_geometric_edge_manifold":True,"notes":"Through rectangular openings. No structural load or collision guarantee."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):return f"Utworzyłem ścianę z {len(r['openings_cm'])} rzeczywistymi otworami na wylot, {r['triangles']} trójkątów. Wymiary i objętość materiału sprawdzone, zamknięta powierzchnia ze ścianami wewnętrznymi otworów. ZIP zawiera GLB i podgląd. Nie sprawdzałem nośności."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,AssertionError,struct.error):return chat.result(BAD)
