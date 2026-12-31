"""Exact bounded three-axis rectilinear CSG, without overlapping interior meshes."""
import base64,collections,io,json,math,re,struct,zipfile,itertools
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
from glb_index_exact065 import pack_raw
BAD="Nie utworzyłem pełnej bryły. Podaj wymiary podstawy oraz 1–6 prostokątnych dodawanych lub wycinanych brył, ich wymiary i pozycje X/Y/Z dolnego narożnika od podstawy. Sprawdzam połączenie, rzeczywiste zmiany objętości i zamkniętą powierzchnię bez wewnętrznych ścian."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
S=r"(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)"
D=r"\s*(?:x|×|na)\s*".join([N]*3)
POS=r"\s*/\s*".join([S]*3)
HEAD=re.compile(rf"(?:zrob|zbuduj|stworz) (?:mi )?(?:(?:jedna )?bryle 3d|model 3d (?:z bryly|bryly)) (?:o wymiarach )?{D} cm")
OP=re.compile(rf"(dodaj|wytnij) (?:bryle|wneke|otwor|prostopadloscian) (?:o wymiarach )?{D} cm od (?:punktu )?{POS} cm")
def cm(x):return round(float(x.replace(",","."))*100)
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");lines=re.split(r"\.(?=\s|$)\s*",t);head=HEAD.fullmatch(lines[0])
 if not head:return None
 if len(lines)<2:return None
 if len(lines)>7 or len(t)>1000:return ()
 ops=[("add",(0,0,0),tuple(map(cm,head.groups())))]
 for line in lines[1:]:
  m=OP.fullmatch(line)
  if not m:return ()
  ops.append(("add" if m[1]=="dodaj" else "cut",tuple(map(cm,m.groups()[4:7])),tuple(map(cm,m.groups()[1:4]))))
 return ops
def cells(ops):
 if not 2<=len(ops)<=7:raise ValueError(BAD)
 ends=[set() for _ in range(3)]
 for mode,p,s in ops:
  if mode not in ("add","cut") or any(not 150<=v<=40000 for v in s) or any(abs(v)>40000 or abs(v+w)>40000 for v,w in zip(p,s)) or p[2]<0:raise ValueError(BAD)
  for k in range(3):ends[k]|={p[k],p[k]+s[k]}
 coords=[sorted(a) for a in ends];dims=[len(a)-1 for a in coords];allcells=set(itertools.product(*(range(v) for v in dims)));solid=set()
 for mode,p,s in ops:
  mask={idx for idx in allcells if all(p[k]<=coords[k][idx[k]] and coords[k][idx[k]+1]<=p[k]+s[k] for k in range(3))}
  changed=mask-solid if mode=="add" else mask&solid
  if not changed:raise ValueError(BAD)
  if mode=="add":solid|=mask
  else:solid-=mask
  if not solid:raise ValueError(BAD)
 def neighbours(q):
  for k in range(3):
   for d in (-1,1):
    r=list(q);r[k]+=d;yield tuple(r)
 def fill(allowed,starts):
  seen=set(starts);todo=list(seen)
  while todo:
   for q in neighbours(todo.pop()):
    if q in allowed and q not in seen:seen.add(q);todo.append(q)
  return seen
 if fill(solid,[next(iter(solid))])!=solid:raise ValueError(BAD)
 empty=allcells-solid;exterior=[p for p in empty if any(v==0 or v==dims[k]-1 for k,v in enumerate(p))]
 if fill(empty,exterior)!=empty:raise ValueError(BAD)
 volume=sum(math.prod(coords[k][q[k]+1]-coords[k][q[k]] for k in range(3)) for q in solid)/1e12
 return coords,solid,volume
def build(ops):
 coords,solid,expected=cells(ops);triangles=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 for q in sorted(solid):
  for k in range(3):
   for sign in (-1,1):
    neighbour=list(q);neighbour[k]+=sign
    if tuple(neighbour) in solid:continue
    a,b=(k+1)%3,(k+2)%3
    uv=[(0,0),(1,0),(1,1),(0,1)]
    points=[]
    for u,v in uv:
     p=[0]*3;p[k]=coords[k][q[k]+(sign>0)];p[a]=coords[a][q[a]+u];p[b]=coords[b][q[b]+v]
     points.append((p[0]/10000,p[2]/10000,-p[1]/10000))
    if sign<0:points.reverse();uv.reverse()
    for ids in ((0,1,2),(0,2,3)):
     pts=[struct.unpack("<3f",struct.pack("<3f",*points[i])) for i in ids];n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
     if not any(n):raise ValueError(BAD)
     for x,i in zip(pts,ids):
      for ax in range(3):low[ax]=min(low[ax],x[ax]);high[ax]=max(high[ax],x[ax])
      buf.extend(struct.pack("<8f",*x,*n,*uv[i]))
     triangles.append(pts)
 if not 4<=len(triangles)<=20000:raise ValueError(BAD)
 # Edge pairing AND vertex link connectivity (reject diagonal pinches).
 edges=collections.defaultdict(list);links=collections.defaultdict(list);vol=0
 for i,(a,b,c) in enumerate(triangles):
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):
   edges[x,y].append(i);links[x].append((y,z))
 if not math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) or any(len(v)!=1 or len(edges.get((b,a),()))!=1 for (a,b),v in edges.items()):raise ValueError(BAD)
 for fan in links.values():
  graph=collections.defaultdict(set)
  for a,b in fan:graph[a].add(b);graph[b].add(a)
  if any(len(v)!=2 for v in graph.values()):raise ValueError(BAD)
  seen={next(iter(graph))};todo=list(seen)
  while todo:
   for v in graph[todo.pop()]-seen:seen.add(v);todo.append(v)
  if seen!=set(graph):raise ValueError(BAD)
 N=len(triangles)
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":N*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob rectilinear CSG"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_z_wycieciami"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"solid","pbrMetallicRoughness":{"baseColorFactor":[.35,.38,.42,1],"roughnessFactor":.8,"metallicFactor":0}}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"buffers":[{"byteLength":len(buf)}]}
 glb=pack_raw(doc,buf);m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=N:raise ValueError(BAD)
 report={"operations":[[mode,[v/100 for v in p],[v/100 for v in s]] for mode,p,s in ops],"triangles":N,"volume_m3":vol,"dimensions_m":m["dims"],"edge_manifold":True,"vertex_manifold":True,"connected_solid":True,"no_enclosed_empty_region":True}
 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return out.getvalue(),png,report
def answer(r):return f"Utworzyłem jedną pełną bryłę z dodanymi i wyciętymi prostopadłościanami: {r['triangles']} trójkątów, {r['volume_m3']:.4f} m³. Sprawdziłem objętość, połączoną zamkniętą powierzchnię i brak wewnętrznych ścian między pełnymi komórkami. Rzeczywisty GLB i podgląd w ZIP, bez oceny nośności."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
