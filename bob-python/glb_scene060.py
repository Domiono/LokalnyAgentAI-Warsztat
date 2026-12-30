"""Measure actual static positions of the selected GLB scene, including node hierarchy.

No mesh modification. Fail closed for skinning, morphing and geometry/node extensions.
"""
import json, math, re, struct
from program_adapters import safe_path
from glb_transforms058 import vector
from glb_bounds059 import integer

MAX_VERTICES=200000
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:wymiary|granice|rozmiar)\s+(?:całej|calej|statycznej)\s+sceny\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip())
 return m[1] if m else None

def identity():return (1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1)
def matrix(node):
 if not isinstance(node,dict) or node.get("extensions") or "skin" in node or "weights" in node:
  raise ValueError("unsupported node")
 if "matrix" in node:
  m=vector(node["matrix"],16)
  if any(k in node for k in ("translation","rotation","scale")) or any(abs(m[i])>1e-8 for i in (3,7,11)) or abs(m[15]-1)>1e-8:raise ValueError("matrix")
  return tuple(m)
 t=vector(node.get("translation",[0,0,0]),3)
 x,y,z,w=vector(node.get("rotation",[0,0,0,1]),4)
 n=x*x+y*y+z*z+w*w
 if abs(n-1)>1e-4 or n<=0:raise ValueError("quaternion")
 k=2/n
 a,b,c=vector(node.get("scale",[1,1,1]),3)
 return ((1-k*(y*y+z*z))*a,k*(x*y+z*w)*a,k*(x*z-y*w)*a,0,
         k*(x*y-z*w)*b,(1-k*(x*x+z*z))*b,k*(y*z+x*w)*b,0,
         k*(x*z+y*w)*c,k*(y*z-x*w)*c,(1-k*(x*x+y*y))*c,0,*t,1)
def multiply(a,b):
 m=tuple(sum(a[k*4+r]*b[c*4+k] for k in range(4)) for c in range(4) for r in range(4))
 if not all(math.isfinite(x) and abs(x)<=1e12 for x in m):raise ValueError("transform limit")
 return m
def point(m,p):
 v=tuple(m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i] for i in range(3))
 if not all(math.isfinite(x) and abs(x)<=1e12 for x in v):raise ValueError("position limit")
 return v
def inspect(read,size,triangles=None,surfaces=None,metrics=None):
 if not 28<=size<=2**31:raise ValueError("size")
 magic,version,declared=struct.unpack("<4sII",read(0,12));n,kind=struct.unpack("<I4s",read(12,8));off=20+n
 if magic!=b"glTF" or version!=2 or declared!=size or kind!=b"JSON" or n>2000000 or n%4 or off+8>size:raise ValueError("header")
 doc=json.loads(read(20,n).decode("utf-8","strict"));length,kind=struct.unpack("<I4s",read(off,8));base=off+8
 if kind!=b"BIN\0" or length%4 or base+length!=size or not isinstance(doc,dict):raise ValueError("BIN")
 buf,views,acc,meshes,nodes,scenes=[doc.get(k) for k in ("buffers","bufferViews","accessors","meshes","nodes","scenes")]
 if not all(isinstance(x,list) for x in (buf,views,acc,meshes,nodes,scenes)) or len(buf)!=1 or not isinstance(buf[0],dict) or "uri" in buf[0] or len(nodes)>1000:raise ValueError("scene")
 bs=integer(buf[0].get("byteLength"))
 if not 0<=length-bs<=3 or not scenes or len(meshes)>512:raise ValueError("buffer")
 si=integer(doc["scene"]) if "scene" in doc else 0 if len(scenes)==1 else None
 if si is None or si>=len(scenes) or not isinstance(scenes[si],dict) or scenes[si].get("extensions"):raise ValueError("default scene")
 surface_reader=None
 if surfaces is not None:
  if triangles is None:raise ValueError("preview")
  from glb_basecolor060 import SurfaceReader
  surface_reader=SurfaceReader(doc,read,base,bs)
 roots=scenes[si].get("nodes")
 if not isinstance(roots,list) or not roots or len(roots)>1000:raise ValueError("roots")
 lo=[math.inf]*3;hi=[-math.inf]*3
 seen=set();cache={};samples=used=primitives=instances=index_reads=triangle_count=0;triangle_modes=True
 def positions(index):
  nonlocal used
  i=integer(index)
  if i in cache:return cache[i]
  a=acc[i]
  if not isinstance(a,dict) or a.get("type")!="VEC3" or a.get("componentType")!=5126 or a.get("normalized",False) or "sparse" in a or a.get("extensions"):raise ValueError("accessor")
  count=integer(a.get("count"));v=views[integer(a.get("bufferView"))]
  ao=integer(a.get("byteOffset",0));vo=integer(v.get("byteOffset",0));vl=integer(v.get("byteLength"));stride=integer(v.get("byteStride",12))
  if not 1<=count<=MAX_VERTICES or integer(v.get("buffer"))!=0 or v.get("extensions") or ao%4 or vo%4 or not 12<=stride<=252 or stride%4 or vo+vl>bs:raise ValueError("view")
  span=(count-1)*stride+12
  if ao+span>vl or used+span>8000000:raise ValueError("buffer limit")
  data=read(base+vo+ao,span)
  if len(data)!=span:raise ValueError("truncation")
  used+=span;cache[i]=(data,count,stride);return cache[i]
 def references(p,count):
  nonlocal index_reads
  if "indices" not in p:return range(count),range(count),count
  a=acc[integer(p["indices"])]
  if not isinstance(a,dict) or a.get("type")!="SCALAR" or a.get("componentType") not in (5121,5123,5125) or a.get("normalized",False) or "sparse" in a or a.get("extensions"):raise ValueError("indices")
  step,code={5121:(1,"B"),5123:(2,"H"),5125:(4,"I")}[a["componentType"]]
  n=integer(a.get("count"));v=views[integer(a.get("bufferView"))]
  ao=integer(a.get("byteOffset",0));vo=integer(v.get("byteOffset",0));vl=integer(v.get("byteLength"))
  if not 1<=n<=300000 or n+index_reads>300000 or integer(v.get("buffer"))!=0 or v.get("extensions") or "byteStride" in v or ao%step or vo%step or vo+vl>bs or ao+n*step>vl:raise ValueError("indices view")
  index_reads+=n
  data=read(base+vo+ao,n*step)
  if len(data)!=n*step:raise ValueError("truncation")
  ordered=[x for (x,) in struct.iter_unpack("<"+code,data)] if triangles is not None else None
  unique=set(ordered) if ordered is not None else {x for (x,) in struct.iter_unpack("<"+code,data)}
  if max(unique)>=count:raise ValueError("index range")
  return sorted(unique),ordered,n
 stack=[(integer(root),identity(),0) for root in reversed(roots)]
 while stack:
  i,parent,depth=stack.pop()
  if i>=len(nodes) or i in seen or depth>64:raise ValueError("hierarchy")
  seen.add(i);node=nodes[i];m=multiply(parent,matrix(node))
  if "mesh" in node:
   mesh=meshes[integer(node["mesh"])]
   if not isinstance(mesh,dict) or "weights" in mesh or mesh.get("extensions"):raise ValueError("mesh")
   ps=mesh.get("primitives")
   if not isinstance(ps,list) or not ps or len(ps)>512:raise ValueError("primitives")
   instances+=1
   for p in ps:
    if not isinstance(p,dict) or p.get("extensions") or "targets" in p or not isinstance(p.get("attributes"),dict):raise ValueError("primitive")
    data,count,stride=positions(p["attributes"].get("POSITION"))
    refs,ordered,draw_count=references(p,count)
    if metrics is not None:
     if p.get("mode",4)!=4 or draw_count%3:triangle_modes=False
     else:triangle_count+=draw_count//3
    if triangles is not None and (p.get("mode",4)!=4 or len(ordered)%3 or len(triangles)+len(ordered)//3>20000):raise ValueError("preview triangle budget")
    vertices={} if triangles is not None else None
    if samples+len(refs)>MAX_VERTICES:raise ValueError("instance budget")
    for j in refs:
     xyz=point(m,struct.unpack_from("<3f",data,j*stride))
     for a,v in enumerate(xyz):lo[a]=min(lo[a],v);hi[a]=max(hi[a],v)
     if vertices is not None:vertices[j]=xyz
    if triangles is not None:
     triangles.extend(tuple(vertices[ordered[i+k]] for k in range(3)) for i in range(0,len(ordered),3))
     if surface_reader is not None:surface_reader.add(p,count,ordered,surfaces)
    samples+=len(refs);primitives+=1
  children=node.get("children",[])
  if not isinstance(children,list) or len(children)>1000:raise ValueError("children")
  stack.extend((integer(child),m,depth+1) for child in reversed(children))
 if not samples:raise ValueError("empty")
 fmt=lambda xyz:" × ".join(f"{0 if abs(x)<.0005 else x:.3f}" for x in xyz)
 dims=[h-l for l,h in zip(lo,hi)]
 if metrics is not None:metrics.update(bytes=size,dims=dims,lo=lo,hi=hi,instances=instances,primitives=primitives,positions=samples,triangles=triangle_count if triangle_modes else None)
 return (f"GLB: wymiary statycznej sceny XYZ {fmt(dims)} m.\n"
         f"Minimum XYZ {fmt(lo)} m; maksimum XYZ {fmt(hi)} m.\n"
         f"Instancje siatek {instances}, prymitywy {primitives}, przeliczone pozycje {samples}. "
         "Y jest osią pionową glTF. Pozycje używane przez prymitywy po hierarchii transformacji w scenie domyślnej; "
         "bez animacji, skinningu, morphów i zmian pliku.")
def run(w,path,triangles=None,surfaces=None,metrics=None):
 p=safe_path(w.root,path,{".glb"})
 with p.open("rb") as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError("read")
   return data
  return inspect(read,size,triangles,surfaces,metrics)
