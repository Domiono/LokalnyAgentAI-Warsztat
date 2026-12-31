"""Generate exact convex compound collision for closed separate convex components.
Godot's own ConvexPolygonShape3D engine forms the hull from verified points.
"""
import base64,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from scene_render066 import scene
from glb_preview060 import raster,cross,sub
from glb_texture_reduce065 import unique
from program_adapters import safe_path
from artifact_photo import MAX_ZIP
BAD="Nie przygotowałem ruchomej kolizji. Wymagam statycznego samodzielnego GLB do 6 MiB, rozłącznych zamkniętych wypukłych części, bez otworów, przecięć i zdegenerowanych powierzchni. Masa 1–500 kg. Nie zastępuję wklęsłych części bryłą z wypełnionymi otworami. Oryginał bez zmian."
P=re.compile(r"(?iu)(?:utwórz|utworz|zbuduj|wygeneruj|zrób|zrob)\s+(?:ruchomą|ruchoma|dynamiczną|dynamiczna|wypukłą|wypukla)\s+kolizj[ęe]\s+(?:do\s+)?Godot\s+(?:z|dla)\s+(?:GLB\s+)?([A-Za-z0-9_./-]{1,160}\.glb)\s+(?:masa|o masie)\s+(\d{1,3}(?:[.,]\d{1,2})?)\s*kg[?!]?")
def request(t):
 m=P.fullmatch(t.strip());return (m[1],float(m[2].replace(",","."))) if m else None
def need(b):
 if not b:raise ValueError(BAD)
def sha(b):return hashlib.sha256(b).hexdigest()
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def bounds(p):return [min(v[i] for v in p) for i in range(3)],[max(v[i] for v in p) for i in range(3)]
def f32(p):return tuple(0. if v==0 else v for v in struct.unpack("<3f",struct.pack("<3f",*p)))
def components(tris):
 need(4<=len(tris)<=3000);points=[];index={};faces=[];edges={}
 for tri in tris:
  vs=[]
  for p in tri:
   p=f32(p);key=tuple(math.floor(v*1e6+.5) for v in p)
   if key not in index:index[key]=len(points);points.append(p)
   j=index[key];need(max(abs(a-b) for a,b in zip(p,points[j]))<=1e-6);vs.append(j)
  need(len(set(vs))==3);j=len(faces);faces.append(vs)
  a,b,c=vs
  for x,y in ((a,b),(b,c),(c,a)):edges.setdefault((min(x,y),max(x,y)),[]).append((j,x,y))
 adj=[[] for _ in faces]
 for rows in edges.values():
  need(len(rows)==2 and rows[0][1:]==rows[1][1:][::-1])
  i,j=rows[0][0],rows[1][0];adj[i].append(j);adj[j].append(i)
 seen=set();groups=[]
 for i in range(len(faces)):
  if i in seen:continue
  stack=[i];group=[];seen.add(i)
  while stack:
   j=stack.pop();group.append(j)
   for k in adj[j]:
    if k not in seen:seen.add(k);stack.append(k)
  ids=sorted({v for k in group for v in faces[k]});p=[points[v] for v in ids];need(4<=len(p)<=512 and len(group)<=1024)
  lo,hi=bounds(p);d=math.sqrt(sum((a-b)**2 for a,b in zip(lo,hi)));need(.001<=d<=100)
  center=tuple(sum(v[i] for v in p)/len(p) for i in range(3));volume=0;worst=0.;tol=max(1e-7,d*2e-6)
  # All faces must bound the same convex polyhedron; positive winding etc.
  for k in sorted(group):
   a,b,c=(points[j] for j in faces[k]);normal=cross(sub(b,a),sub(c,a));length=math.sqrt(dot(normal,normal));need(length>max(1e-16,d*d*1e-10))
   need(dot(normal,sub(center,a))/length<-tol)
   dist=max(dot(normal,sub(v,a))/length for v in p);need(dist<=tol);worst=max(worst,dist)
   volume+=dot(sub(a,center),cross(sub(b,center),sub(c,center)))/6
  need(volume>d**3*1e-9)
  groups.append({"points":p,"faces":len(group),"volume_m3":volume,"bounds_m":[lo,hi],"max_plane_error_m":worst})
 need(1<=len(groups)<=24 and sum(len(g["points"]) for g in groups)<=1500)
 # Conservative AABB separation: overlapping/touching volumes can't be proved
 # independent with this lightweight host; don't silently generate intersecting bodies.
 for i,g in enumerate(groups):
  for h in groups[:i]:
   a,b=g["bounds_m"];c,d=h["bounds_m"]
   need(any(b[k]<=c[k]+1e-7 or d[k]<=a[k]+1e-7 for k in range(3)))
 return groups
def build(raw,mass):
 need(1<=mass<=500);doc,bc=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique)
 for row in doc.get("nodes",[])+doc.get("meshes",[]):
  name=row.get("name","");need(isinstance(name,str) and not re.search(r"(?i)[-_ ](?:col|convcol|colonly|convcolonly|rigid|navmesh|occluder|noimp|nocol|vehicle|wheel)$",name))
 tris,m,_=scene(raw);need(all(abs(v)<=100 for v in m["lo"]+m["hi"]))
 groups=components(tris)
 # Resource paths are relative to the generated scene, no hardcoded project or external URL.
 text=[f'[gd_scene load_steps={len(groups)+2} format=3]','', '[ext_resource type="PackedScene" path="model.glb" id="1_visual"]','']
 for i,g in enumerate(groups):
  values=', '.join(format(v,'.9g') for p in g["points"] for v in p)
  text.extend([f'[sub_resource type="ConvexPolygonShape3D" id="Convex_{i}"]',f'points = PackedVector3Array({values})',''])
 text.extend(['[node name="BobDynamicProp" type="RigidBody3D"]',f'mass = {mass:g}','','[node name="Visual" parent="." instance=ExtResource("1_visual")]',''])
 for i in range(len(groups)):text.extend([f'[node name="Collision_{i}" type="CollisionShape3D" parent="."]',f'shape = SubResource("Convex_{i}")',''])
 scene_text='\n'.join(text).encode();png=raster(tris,"iso");report={"source_sha256":sha(raw),"triangles":len(tris),"mass_kg":mass,"dimensions_m":m["dims"],"components":[{**g,"points":len(g["points"])} for g in groups],"convex_only":True,"visual_glb_unchanged":True,"collision_scene":"dynamic_prop.tscn","weld_tolerance_m":1e-6,"physics_measured":False}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("dynamic_prop.tscn",scene_text);z.writestr("model.glb",raw);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 blob=b.getvalue();need(len(blob)<=MAX_ZIP);return blob,png,report
def answer(r):return f"Przygotowałem ruchomy obiekt do Godot 4: RigidBody3D, masa {r['mass_kg']:g} kg i {len(r['components'])} oddzielnych wypukłych kolizji. Sprawdziłem zamknięcie i wypukłość rzeczywistych {r['triangles']} trójkątów. W ZIP jest dynamic_prop.tscn i oryginalny model.glb; wypakuj je razem do jednego folderu projektu Godot. Podgląd geometrii, symulacji gry jeszcze nie mierzyłem. Oryginał bez zmian."
def handle(chat,cmd):
 try:
  path,mass=cmd;p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  blob,png,r=build(raw,mass);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
