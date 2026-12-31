"""Model-free through-hole prism with paired arbitrary contours and verified edge manifold."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_polygon063 import cm,orient,on,intersects,triangulate
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem bryły z otworem. Podaj dwa obrysy X/Z z taką samą liczbą 3–20 punktów w zgodnej kolejności, otwór całkowicie wewnątrz obrysu, bez przecinania krawędzi i wysokość 1–400 cm."
LEAD="wytlocz obrys z otworem:"
N=r"-?[0-9]{1,3}(?:[.,][0-9]{1,2})?"
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 if len(t)>1000:return ()
 m=re.fullmatch(r"(.+?) cm otwor: (.+?) cm wysokosc ([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*cm",t[len(LEAD):].strip())
 if not m:return ()
 def points(value):
  rows=value.split(";");out=[]
  if not 3<=len(rows)<=20:return None
  for r in rows:
   q=re.fullmatch(rf"\s*({N})\s*/\s*({N})\s*",r)
   if not q:return None
   out.append(tuple(cm(x) for x in q.groups()))
  return out
 outer,inner=points(m[1]),points(m[2])
 return (outer,inner,cm(m[3])) if outer and inner else ()
def area(points):
 return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(points,points[1:]+points[:1]))
def inside(point,poly):
 if any(on(a,b,point) for a,b in zip(poly,poly[1:]+poly[:1])):return False
 x,y=point;winding=0
 for a,b in zip(poly,poly[1:]+poly[:1]):
  if a[1]<=y<b[1] and orient(a,b,point)>0:winding+=1
  if b[1]<=y<a[1] and orient(a,b,point)<0:winding-=1
 return winding!=0
def checked(outer,inner):
 if len(outer)!=len(inner) or not 3<=len(outer)<=20:raise ValueError(BAD)
 # Existing exact integer simple-polygon validation; keep the paired vertex order.
 _,_,oa=triangulate(outer);_,_,ia=triangulate(inner)
 if ia>=oa or area(outer)*area(inner)<=0:raise ValueError(BAD)
 if area(outer)<0:outer=list(reversed(outer));inner=list(reversed(inner))
 if not all(inside(p,outer) for p in inner):raise ValueError(BAD)
 n=len(outer);oedges=list(zip(outer,outer[1:]+outer[:1]));iedges=list(zip(inner,inner[1:]+inner[:1]));spokes=list(zip(outer,inner))
 if any(intersects(a,b,c,d) for a,b in oedges for c,d in iedges):raise ValueError(BAD)
 for i,(a,b) in enumerate(spokes):
  for j,(c,d) in enumerate(oedges):
   if j not in (i,(i-1)%n) and intersects(a,b,c,d):raise ValueError(BAD)
  for j,(c,d) in enumerate(iedges):
   if j not in (i,(i-1)%n) and intersects(a,b,c,d):raise ValueError(BAD)
  for c,d in spokes[:i]:
   if intersects(a,b,c,d):raise ValueError(BAD)
 faces=[]
 # Each sector lies between two consecutive matched spokes. Both triangles
 # must have positive signed 2D area; a self-crossing or reversed sector fails.
 for i in range(n):
  j=(i+1)%n;a,b,c,d=outer[i],outer[j],inner[j],inner[i]
  if min(orient(a,b,c),orient(a,c,d))<=0:raise ValueError(BAD)
  faces.extend(((i,j,n+j),(i,n+j,n+i)))
 allpts=outer+inner
 if sum(orient(allpts[a],allpts[b],allpts[c]) for a,b,c in faces)!=oa-ia:raise ValueError(BAD)
 return outer,inner,faces,oa,ia
def build(cmd):
 if not cmd:raise ValueError(BAD)
 outer,inner,height=cmd
 if not 100<=height<=40000:raise ValueError(BAD)
 outer,inner,faces,oa,ia=checked(outer,inner);n=len(outer);pts=outer+inner;H=height/10000.;base=[(x/10000,0,z/10000) for x,z in pts];top=[(x,H,z) for x,_,z in base]
 lo=[min(p[i] for p in base) for i in range(3)];hi=[max(p[i] for p in top) for i in range(3)]
 def uv(p):return ((p[0]-lo[0])/(hi[0]-lo[0]),(p[2]-lo[2])/(hi[2]-lo[2]))
 tris=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,uvs):
  normal=norm(cross(sub(b,a),sub(c,a)))
  if not any(normal):raise ValueError(BAD)
  actual=[]
  for p,t in zip((a,b,c),uvs):
   f=struct.unpack("<3f",struct.pack("<3f",*p));actual.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*normal,*t))
  tris.append(actual)
 for a,b,c in faces:
  tri(base[a],base[b],base[c],[uv(base[i]) for i in (a,b,c)])
  tri(top[a],top[c],top[b],[uv(top[i]) for i in (a,c,b)])
 # Outer boundary CCW, inner boundary reversed for outward-facing cavity walls.
 for start,reverse in ((0,False),(n,True)):
  for k in range(n):
   i=start+k;j=start+(k+1)%n
   if reverse:i,j=j,i
   tri(base[i],top[i],top[j],[(0,0),(0,1),(1,1)])
   tri(base[i],top[j],base[j],[(0,0),(1,1),(1,0)])
 edges=collections.Counter();vol=0
 for a,b,c in tris:
  vol+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 expect=(oa-ia)/2e8*H
 if not math.isclose(vol,expect,rel_tol=1e-6,abs_tol=1e-9) or any(v!=1 or edges[b,a]!=1 for (a,b),v in edges.items()):raise ValueError(BAD)
 count=len(tris)*3;acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob hollow outline extrusion"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"obrys_z_otworem"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"frame","pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=8*n or abs(m["dims"][1]-H)>1e-6 or abs(m["lo"][1])>1e-8:raise ValueError(BAD)
 png=raster(tris,"iso");report={"outer_cm":[[x/100,z/100] for x,z in outer],"inner_cm":[[x/100,z/100] for x,z in inner],"height_cm":height/100,"solid_area_m2":(oa-ia)/2e8,"hole_area_m2":ia/2e8,"volume_m3":vol,"triangles":len(tris),"edge_pairs":len(edges)//2,"closed_geometric_edge_manifold":True,"through_hole":True,"dimensions_m":m["dims"],"notes":"Paired simple outline and through-hole, not an engineering load/collision guarantee."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return b.getvalue(),png,report
def answer(r):return f"Wytłoczyłem własną bryłę z otworem na wylot: {len(r['outer_cm'])} punktów obrysu i tyle samo punktów otworu, {r['triangles']} trójkątów. Pole otworu {r['hole_area_m2']:.3f} m², wysokość {r['height_cm']:.1f} cm. Sprawdziłem zamknięte krawędzie, objętość i rzeczywiste ściany otworu. Pobierz GLB z ZIP. Podgląd nie jest fotorealistyczny; nie sprawdzałem nośności."
def handle(chat,cmd):
 try:
  a,png,r=build(cmd);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
