"""Convex bevelled solid and two disjoint curved/box components, plus open surface."""
import hashlib,io,json,re,struct,zipfile,math
from sketch_glb060 import build
from world_pbr_fixture068 import make as plane
from glb_texture_reduce_fixture065 import parse,pack
Q="Utwórz ruchomą kolizję Godot z GLB prop.glb masa 4,5 kg"
Q2="Zbuduj dynamiczną kolizję do Godot dla compound.glb o masie 12 kg"
BAD="Utwórz ruchomą kolizję Godot z GLB plane.glb masa 4 kg"
BAD2="Utwórz ruchomą kolizję Godot z GLB concave.glb masa 4 kg"
def model(two=False):
 mat={"id":"wood","color":[.31,.16,.07],"roughness":.7,"metallic":0.,"texture":"wood"}
 p={"name":"crate","shape":"box","position":[0,0,.4],"size":[1,.6,.8],"rotation":[0.,0.,0.],"material":"wood","bevel":0.}
 q={"name":"cylinder","shape":"cylinder","position":[1.1,0,.25],"size":[.45,.45,.5],"rotation":[0.,0.,0.],"material":"wood","bevel":0.}
 return build({"name":"prop","materials":[mat],"parts":[p,q] if two else [p]})
def concave():
 # Actual connected concave rectilinear pocket with through-hole.
 from solid_boolean067 import build as build_solid,request
 from solid_boolean_fixture067 import Q as command
 blob,*_=build_solid(request(command))
 with zipfile.ZipFile(io.BytesIO(blob)) as z:return z.read("model.glb")
def fixtures():
 return {"prop.glb":model(),"compound.glb":model(True),"plane.glb":plane(),"concave.glb":concave()}
CASES=[("crate",Q,"prop.glb",True),("compound",Q2,"compound.glb",True),("open",BAD,"plane.glb",False),("concave",BAD2,"concave.glb",False)]
def verify(archive,name,raw=None):
 raw=fixtures()["prop.glb" if name=="crate" else "compound.glb"] if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"dynamic_prop.tscn","model.glb","preview.png","report.json"} and z.testzip() is None
  assert z.read("model.glb")==raw;scene=z.read("dynamic_prop.tscn").decode();r=json.loads(z.read("report.json"))
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert r["source_sha256"]==hashlib.sha256(raw).hexdigest() and r["visual_glb_unchanged"] and r["convex_only"]
 count=1 if name=="crate" else 2;mass=4.5 if name=="crate" else 12
 assert r["mass_kg"]==mass and len(r["components"])==count
 assert scene.count('type="ConvexPolygonShape3D"')==count and scene.count('type="CollisionShape3D"')==count and 'type="RigidBody3D"' in scene and 'path="model.glb"' in scene
 # Independent all exact source vertices appear among packed shape points; no fabricated geometry.
 from glb_scene060 import inspect
 tris=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris)
 expected={struct.unpack("<3f",struct.pack("<3f",*p)) for t in tris for p in t};actual=set()
 for line in re.findall(r"points = PackedVector3Array\(([^)]+)\)",scene):
  vals=list(map(float,line.split(", ")))
  actual.update(struct.unpack("<3f",struct.pack("<3f",*vals[i:i+3])) for i in range(0,len(vals),3))
 assert actual<=expected and all(any(max(abs(a-b) for a,b in zip(p,q))<=1e-6 for q in actual) for p in expected) and r["triangles"]==len(tris)
 return r
