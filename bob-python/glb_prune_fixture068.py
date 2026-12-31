"""Actual prior PBR edit + pivot copy leaves obsolete mesh/texture records."""
import copy,hashlib,io,json,random,zipfile
from glb_texture_reduce_fixture065 import parse,pack,png
from glb_pbr_bind065 import bind
from glb_pbr_bind_fixture065 import fixtures as original_fixture
from mesh_pivot068 import build as pivot
Q="Usuń nieużywane zasoby w modelu prop.glb"
BAD="Usuń nieużywane zasoby w modelu custom.glb"
SAME="Wyczyść zbędne zasoby w modelu clean.glb"
def maps(seed,size=64):
 r=random.Random(seed)
 c=bytes(r.randrange(20,190) for _ in range(size*size*3));normal=bytes(v for i in range(size*size) for v in (r.randrange(111,145),r.randrange(111,145),253));orm=bytes(v for i in range(size*size) for v in (255,r.randrange(80,210),25))
 return [png(size,size,x) for x in (c,normal,orm)]
def actual_source(first=None,second=None):
 raw=original_fixture()["prop.glb"]
 # Both operations are already-shipped real PBR binding, not fabricated dead maps.
 first=maps(99) if first is None else first;second=maps(142) if second is None else second
 raw,_,_=bind(raw,first,"paint")
 raw,_,_=bind(raw,second,"paint")
 bundle,_,_=pivot(raw,"plate","left")
 with zipfile.ZipFile(io.BytesIO(bundle)) as z:raw=z.read("model.glb")
 # A hidden node intentionally keeps the other material/mesh in use.
 d,data=parse(raw);d["nodes"].append({"name":"hidden_variant","mesh":d["nodes"][1]["mesh"],"translation":[3,0,0]})
 return pack(d,data)
def fixtures():
 src=actual_source();d,data=parse(src);d["extras"]={"custom":{"mesh_index":0}}
 return {"prop.glb":src,"custom.glb":pack(d,data),"clean.glb":original_fixture()["prop.glb"]}
def payload(d,b,index):
 v=d["bufferViews"][index];p=v.get("byteOffset",0);return b[p:p+v["byteLength"]]
def canonical(d,b):
 """Independent recursive expansion from all nodes to actual retained payloads."""
 def view(i):
  v=copy.deepcopy(d["bufferViews"][i]);v.pop("byteOffset",None);return v,hashlib.sha256(payload(d,b,i)).hexdigest()
 def acc(i):
  a=copy.deepcopy(d["accessors"][i]);a["bufferView"]=view(a["bufferView"]);return a
 def texture(i):
  t=copy.deepcopy(d["textures"][i]);im=copy.deepcopy(d["images"][t["source"]]);im["bufferView"]=view(im["bufferView"]);t["source"]=im
  if "sampler" in t:t["sampler"]=d["samplers"][t["sampler"]]
  return t
 def mat(i):
  m=copy.deepcopy(d["materials"][i]);p=m.get("pbrMetallicRoughness",{})
  for x,k in ((p,"baseColorTexture"),(p,"metallicRoughnessTexture"),(m,"normalTexture"),(m,"occlusionTexture"),(m,"emissiveTexture")):
   if k in x:x[k]["index"]=texture(x[k]["index"])
  return m
 def mesh(i):
  m=copy.deepcopy(d["meshes"][i])
  for p in m["primitives"]:
   p["attributes"]={k:acc(v) for k,v in p["attributes"].items()}
   if "indices" in p:p["indices"]=acc(p["indices"])
   if "material" in p:p["material"]=mat(p["material"])
  return m
 nodes=copy.deepcopy(d["nodes"])
 for n in nodes:
  if "mesh" in n:n["mesh"]=mesh(n["mesh"])
 return nodes
def verify(archive,raw=None):
 raw=fixtures()["prop.glb"] if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  out=z.read("model.glb");r=json.loads(z.read("report.json"));old,ob=parse(raw);new,nb=parse(out)
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert canonical(old,ob)==canonical(new,nb)
 assert new["nodes"][-1]["name"]=="hidden_variant" and new["scenes"]==old["scenes"]
 assert r["file_before"]==len(raw) and r["file_after"]==len(out) and r["saved_bytes"]==len(raw)-len(out)>0
 assert r["nodes_preserved"]==3 and r["triangles"]==24 and r["all_retained_resource_bytes_identical"]
 assert r["removed"]["meshes"]==1 and r["removed"]["images"]==3 and r["removed"]["textures"]==3
 assert r["source_sha256"]==hashlib.sha256(raw).hexdigest() and r["output_sha256"]==hashlib.sha256(out).hexdigest()
 return r
