"""Align a named static GLB subtree to another in scene coordinates without changing binary assets."""
import base64,copy,io,json,math,re,struct,zipfile,zlib,hashlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect,matrix,multiply,identity
from glb_bounds059 import integer
from glb_preview060 import raster
from glb_pbr_bind065 import unique
from program_adapters import safe_path
BAD="Nie ustawiłem obiektu GLB. Wymagam dwóch odrębnych jednoznacznych nazw w statycznej scenie GLB do 6 MiB, nieosobliwych transformacji, odstępu 0–10000 cm i braku nakładania objętości obrysów z innymi obiektami. Oryginał bez zmian."
RE=re.compile(r"(?iu)(?:ustaw|przesuń|przesun)\s+obiekt\s+([A-Za-z0-9_-]{1,80})\s+(nad|pod|na lewo od|na prawo od|przed|za)\s+obiektem\s+([A-Za-z0-9_-]{1,80})\s+w\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s*,?\s*(?:odstęp|odstep)\s+([0-9]{1,5})\s*cm[?!]?")
DIRECTIONS={"nad":(1,1),"pod":(1,-1),"na lewo od":(0,-1),"na prawo od":(0,1),"przed":(2,1),"za":(2,-1)}
def request(text):
 m=RE.fullmatch(text.strip())
 return (m[4],m[1],m[3],m[2].lower(),int(m[5])) if m else None
def sha(x):return hashlib.sha256(x).hexdigest()
def bounds(tri):
 if not tri:raise ValueError(BAD)
 return [[min(p[k] for t in tri for p in t) for k in range(3)],[max(p[k] for t in tri for p in t) for k in range(3)]]
def overlap(a,b):
 return all(min(a[1][k],b[1][k])-max(a[0][k],b[0][k])>1e-7 for k in range(3))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def local_delta(m,d):
 a,b,c=m[:3],m[4:7],m[8:11];det=dot(a,cross(b,c));scale=math.sqrt(dot(a,a)*dot(b,b)*dot(c,c))
 if not scale or abs(det)/scale<1e-8:raise ValueError(BAD)
 t=[dot(d,cross(b,c))/det,dot(d,cross(c,a))/det,dot(d,cross(a,b))/det]
 if any(not math.isfinite(x) or abs(x)>10000 for x in t):raise ValueError(BAD)
 return t
def ranges(doc):
 records={};cursor=0
 nodes=doc["nodes"]
 def visit(i,parent,depth):
  nonlocal cursor
  if i in records or depth>64:raise ValueError(BAD)
  n=nodes[i];start=cursor;rec={"start":start,"parent":parent,"world":multiply(parent,matrix(n))}
  records[i]=rec
  if "mesh" in n:
   for p in doc["meshes"][integer(n["mesh"])]["primitives"]:
    a=doc["accessors"][integer(p["indices"] if "indices" in p else p["attributes"]["POSITION"])]
    count=integer(a["count"])
    if p.get("mode",4)!=4 or count%3:raise ValueError(BAD)
    cursor+=count//3
  rec["own_end"]=cursor
  for child in n.get("children",[]):visit(integer(child),rec["world"],depth+1)
  rec["end"]=cursor
 for i in doc["scenes"][0]["nodes"]:visit(integer(i),identity(),0)
 return records,cursor
def build(raw,source,target,relation,gap_cm):
 if source==target or relation not in DIRECTIONS or not 0<=gap_cm<=10000:raise ValueError(BAD)
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 tri=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tri)
 records,total=ranges(doc)
 if total!=len(tri):raise ValueError(BAD)
 def get(name):
  ids=[i for i in records if doc["nodes"][i].get("name")==name]
  if len(ids)!=1:raise ValueError(BAD)
  return ids[0],records[ids[0]]
 si,s=get(source);ti,t=get(target)
 if min(s["end"],t["end"])>max(s["start"],t["start"]):raise ValueError(BAD)
 start,end=s["start"],s["end"]
 a,b=bounds(tri[start:end]),bounds(tri[t["start"]:t["end"]])
 if any(q[1][k]-q[0][k]<1e-8 for q in (a,b) for k in range(3)):raise ValueError(BAD)
 axis,sign=DIRECTIONS[relation];gap=gap_cm/100
 delta=[(b[0][k]+b[1][k]-a[0][k]-a[1][k])/2 for k in range(3)]
 delta[axis]=b[1][axis]+gap-a[0][axis] if sign>0 else b[0][axis]-gap-a[1][axis]
 if any(abs(x)>10000 for x in delta) or max(abs(x) for x in delta)<1e-9:raise ValueError(BAD)
 moved=[[p[k]+delta[k] for k in range(3)] for p in a]
 for rec in records.values():
  x,y=rec["start"],rec["own_end"]
  if x==y or start<=x<end:continue
  if overlap(moved,bounds(tri[x:y])):raise ValueError(BAD)
 d=local_delta(s["parent"],delta);node=doc["nodes"][si]
 key="matrix" if "matrix" in node else "translation"
 if key=="matrix":node[key][12:15]=[x+y for x,y in zip(node[key][12:15],d)]
 else:node[key]=[x+y for x,y in zip(node.get(key,[0,0,0]),d)]
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);size=20+len(js)+len(chunk)
 if size>CAP:raise ValueError(BAD)
 out=struct.pack("<4sIII4s",b"glTF",2,size,len(js),b"JSON")+js+chunk
 after=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=after)
 if len(after)!=len(tri) or parse(out)[1]!=chunk:raise ValueError(BAD)
 for i,(before,now) in enumerate(zip(tri,after)):
  dd=delta if start<=i<end else (0,0,0)
  if any(not math.isclose(x+dd[k],y,rel_tol=1e-9,abs_tol=1e-7) for p,q in zip(before,now) for k,(x,y) in enumerate(zip(p,q))):raise ValueError(BAD)
 verified=bounds(after[start:end])
 actual_gap=verified[0][axis]-b[1][axis] if sign>0 else b[0][axis]-verified[1][axis]
 if abs(actual_gap-gap)>1e-7:raise ValueError(BAD)
 png=raster(after,"iso")
 r={"source_sha256":sha(raw),"output_sha256":sha(out),"bin_sha256":sha(chunk[8:]),"source_node":source,"target_node":target,"relation":relation,"world_axis":"XYZ"[axis],"axis_sign":sign,"gap_m":actual_gap,"moving_bounds_before":a,"moving_bounds_after":verified,"target_bounds":b,"world_delta_m":delta,"parent_local_delta_m":d,"moved_triangles":end-start,"scene_triangles":len(tri),"bin_unchanged":True,"note":"AABB volume tests only; no physical surface contact or physics simulation."}
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return buf.getvalue(),png,r
def answer(r):return f"Ustawiłem obiekt {r['source_node']} {r['relation']} {r['target_node']}: odstęp obrysów {r['gap_m']*100:.1f} cm, wyrównanie po dwóch pozostałych osiach. Przesunąłem {r['moved_triangles']} trójkątów wraz z poddrzewem; inne obiekty, UV i materiały zachowane. Oś {r['world_axis']} ({'+' if r['axis_sign']>0 else '-'}) w scenie glTF. Sprawdziłem nakładanie objętości obrysów, nie fizyczny kontakt siatek. Podgląd bez tekstur; oryginał bez zmian."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,*cmd[1:]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
