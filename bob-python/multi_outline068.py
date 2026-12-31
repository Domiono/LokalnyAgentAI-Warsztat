"""Exact vertical-slab triangulation of independent polygonal through holes."""
import base64,collections,hashlib,io,json,math,re,struct,zipfile
from fractions import Fraction as F
from natural_chat import fold
from glb_polygon063 import cm,orient,intersects,triangulate
from glb_hollow_outline067 import inside,area
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
from glb_index_exact065 import pack_raw
BAD="Nie utworzyłem jednej bryły z niezależnymi otworami. Podaj wysokość, obrys zewnętrzny i 1–3 osobne obrysy otworów, każdy po 3–20 punktów X/Z w cm, w kolejności dookoła. Otwory muszą leżeć całkowicie wewnątrz i nie dotykać siebie ani krawędzi. Nie wymagam dopasowania liczby punktów."
HEAD=re.compile(r"(?:zrob|stworz|zbuduj|wytlocz|wymodeluj) (?:mi )?(?:bryle 3d|model 3d|bryle) z obrysu(?: z otworami)? o wysokosci ([0-9]{1,3}(?:[.,][0-9]{1,2})?) cm")
P=re.compile(r"(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*/\s*(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)")
def request(text):
 if not isinstance(text,str) or len(text)>2000:return None
 t=" ".join(fold(text).split()).rstrip(" .!?");lines=re.split(r"\.(?=\s|$)\s*",t);head=HEAD.fullmatch(lines[0])
 if not head:return None
 if not 3<=len(lines)<=5:return ()
 outlines=[]
 for i,row in enumerate(lines[1:]):
  m=re.fullmatch(r"(?:obrys zewnetrzny|obrys)(?::| to)? (.+) cm" if i==0 else r"(?:otwor|wytnij otwor)(?::| to)? (.+) cm",row)
  if not m:return ()
  points=[]
  for r in m[1].split(";"):
   q=P.fullmatch(r.strip())
   if not q:return ()
   points.append(tuple(cm(v) for v in q.groups()))
  if not 3<=len(points)<=20:return ()
  outlines.append(points)
 return outlines,cm(head[1])
def edges(p):return list(zip(p,p[1:]+p[:1]))
def checked(outlines):
 if not 2<=len(outlines)<=4:raise ValueError(BAD)
 for p in outlines:triangulate(p)
 outer=outlines[0];holes=outlines[1:]
 for i,h in enumerate(holes):
  if not all(inside(p,outer) for p in h) or any(intersects(a,b,c,d) for a,b in edges(outer) for c,d in edges(h)):raise ValueError(BAD)
  for other in holes[:i]:
   if any(intersects(a,b,c,d) for a,b in edges(other) for c,d in edges(h)) or any(inside(p,other) for p in h) or any(inside(p,h) for p in other):raise ValueError(BAD)
 expect=abs(area(outer))-sum(abs(area(h)) for h in holes)
 if expect<=0:raise ValueError(BAD)
 return expect
def dissect(outlines):
 expected=checked(outlines)
 seg=[e for p in outlines for e in edges(p)];xs=sorted({x for p in outlines for x,z in p})
 def height(e,x):
  a,b=e
  return F(a[1])+F((x-a[0])*(b[1]-a[1]),b[0]-a[0])
 # Exact y levels along every vertical seam; both neighboring cells subdivide
 # their vertical sides using the same set. A hole beginning at a seam cannot
 # leave a T-junction in the caps.
 levels={}
 for x in xs:
  ys=set()
  for a,b in seg:
   if min(a[0],b[0])<=x<=max(a[0],b[0]):
    if a[0]==b[0]:ys.update((F(a[1]),F(b[1])))
    else:ys.add(height((a,b),x))
  levels[x]=sorted(ys)
 faces=[]
 for x,z in zip(xs,xs[1:]):
  mid=F(x+z,2)
  active=sorted([e for e in seg if min(e[0][0],e[1][0])<mid<max(e[0][0],e[1][0])],key=lambda e:height(e,mid))
  if len(active)%2:raise ValueError(BAD)
  for low,high in zip(active[::2],active[1::2]):
   a,b=height(low,x),height(low,z);c,d=height(high,x),height(high,z)
   if a>c or b>d or height(low,mid)>=height(high,mid):raise ValueError(BAD)
   ring=[(F(x),a),(F(z),b)]
   ring.extend((F(z),v) for v in levels[z] if b<v<d)
   ring.extend(((F(z),d),(F(x),c)))
   ring.extend((F(x),v) for v in reversed(levels[x]) if a<v<c)
   clean=[]
   for p in ring:
    if not clean or p!=clean[-1]:clean.append(p)
   if clean[0]==clean[-1]:clean.pop()
   if len(clean)<3:raise ValueError(BAD)
   center=(mid,(height(low,mid)+height(high,mid))/2)
   for a,b in zip(clean,clean[1:]+clean[:1]):
    if orient(center,a,b)<=0:raise ValueError(BAD)
    faces.append((center,a,b))
 if not faces or len(faces)>6000 or sum(orient(a,b,c) for a,b,c in faces)!=expected:raise ValueError(BAD)
 # Only unpaired cap edges are actual exterior or cavity boundary.
 es=collections.Counter((a,b) for t in faces for a,b in zip(t,t[1:]+t[:1]))
 if any(v!=1 for v in es.values()):raise ValueError(BAD)
 boundary=[(a,b) for a,b in es if (b,a) not in es]
 return faces,boundary,expected
def build(cmd):
 if len(cmd)!=2:raise ValueError(BAD)
 outlines,h=cmd
 if not 100<=h<=40000:raise ValueError(BAD)
 faces,boundary,area2=dissect(outlines);H=h/10000.;buf=bytearray();tris=[]
 minx=min(x for x,z in outlines[0])/10000;maxx=max(x for x,z in outlines[0])/10000
 minz=min(z for x,z in outlines[0])/10000;maxz=max(z for x,z in outlines[0])/10000
 def point(p,y):return float(p[0]/10000),y,float(p[1]/10000)
 def uv(p):return ((p[0]-minx)/(maxx-minx),(p[2]-minz)/(maxz-minz))
 def tri(a,b,c,t):
  pts=[struct.unpack("<3f",struct.pack("<3f",*p)) for p in (a,b,c)]
  n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
  if not any(n) or len(set(pts))!=3:raise ValueError(BAD)
  for p,s in zip(pts,t):buf.extend(struct.pack("<8f",*p,*n,*s))
  tris.append(pts)
 for a,b,c in faces:
  low=[point(p,0) for p in (a,b,c)];high=[point(p,H) for p in (a,c,b)]
  tri(*low,[uv(p) for p in low]);tri(*high,[uv(p) for p in high])
 for a,b in boundary:
  A,B,C,D=point(a,0),point(a,H),point(b,H),point(b,0)
  tri(A,B,C,[(0,0),(0,1),(1,1)]);tri(A,C,D,[(0,0),(1,1),(1,0)])
 if not 4<=len(tris)<=20000:raise ValueError(BAD)
 es=collections.Counter();links=collections.defaultdict(list);vol=0
 for a,b,c in tris:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):es[x,y]+=1;links[x].append((y,z))
 expected=area2/2e8*H;genus=len(outlines)-1
 if not math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-9) or any(v!=1 or es[y,x]!=1 for (x,y),v in es.items()) or len(links)-len(es)//2+len(tris)!=2-2*genus:raise ValueError(BAD)
 for fan in links.values():
  graph=collections.defaultdict(set)
  for a,b in fan:graph[a].add(b);graph[b].add(a)
  if any(len(v)!=2 for v in graph.values()):raise ValueError(BAD)
  seen={next(iter(graph))};todo=list(seen)
  while todo:
   for v in graph[todo.pop()]-seen:seen.add(v);todo.append(v)
  if seen!=set(graph):raise ValueError(BAD)
 n=len(tris);low=[min(v[i] for t in tris for v in t) for i in range(3)];high=[max(v[i] for t in tris for v in t) for i in range(3)]
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":n*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob exact independent polygonal holes"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_z_otworami"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"solid","pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"buffers":[{"byteLength":len(buf)}]}
 glb=pack_raw(doc,buf);m={};inspect(lambda i,k:glb[i:i+k],len(glb),metrics=m)
 if m["triangles"]!=n or any(abs(a-b)>1e-6 for a,b in zip(m["dims"],(maxx-minx,H,maxz-minz))):raise ValueError(BAD)
 report={"outlines_cm":[[[x/100,z/100] for x,z in p] for p in outlines],"height_cm":h/100,"dimensions_m":m["dims"],"triangles":n,"volume_m3":vol,"area_m2":area2/2e8,"holes":genus,"genus":genus,"edge_manifold":True,"vertex_manifold":True,"model_invoked":False,"glb_sha256":hashlib.sha256(glb).hexdigest()}
 png=raster(tris,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return out.getvalue(),png,report
def answer(r):return f"Utworzyłem jedną bryłę z {r['holes']} niezależnymi otworami na wylot, {r['triangles']} trójkątów. Wysokość {r['height_cm']:g} cm, pole materiału {r['area_m2']:.4f} m². Sprawdziłem objętość, połączenia i zamkniętą geometrycznie powierzchnię materiału, bez sztucznych ścian wewnętrznych. Rzeczywisty GLB z UV i podglądem w ZIP; bez obliczeń wytrzymałości."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
