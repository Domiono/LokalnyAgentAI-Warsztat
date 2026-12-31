"""Actual subtree extraction with nested transforms, multiple materials and excluded ancestor mesh."""
import copy,io,json,struct,zipfile,hashlib,math
from glb_pbr_bind_fixture065 import parse
from glb_relative_place_fixture066 import FILES as layout
from sketch_glb060 import build
from glb_scene060 import inspect
Q1="Wydziel obiekt cargo_group wraz z podobiektami z modelu GLB layout.glb jako osobny model"
Q2="Wyodrębnij zespół kept z GLB cabinet.glb jako oddzielny model"
def pack(doc,b):
 js=json.dumps(doc,separators=(",",":")).encode();js+=b" "*((-len(js))%4)
 return struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(b),len(js),b"JSON")+js+struct.pack("<I4s",len(b),b"BIN\0")+b
def files():
 f={"layout.glb":layout["layout.glb"],"duplicate.glb":layout["duplicate.glb"]}
 # Duplicate name relevant to selection; use both actual root names.
 doc,b=parse(f["layout.glb"]);d=copy.deepcopy(doc);d["nodes"][3]["name"]="cargo_group";f["duplicate.glb"]=pack(d,b)
 for kind in ("animation","orphan","shared","whole"):
  d=copy.deepcopy(doc)
  if kind=="animation":d["animations"]=[]
  elif kind=="orphan":d["nodes"].append({"name":"orphan","mesh":0})
  elif kind=="shared":
   ix=d["meshes"][1]["primitives"][0]["attributes"]["POSITION"];d["accessors"].append(copy.deepcopy(d["accessors"][ix]))
  else:
   root=d["scenes"][0]["nodes"];d["scenes"][0]["nodes"]=[len(d["nodes"])];d["nodes"].append({"name":"whole","children":root})
  f[kind+".glb"]=pack(d,b)
 def mat(name,surface,color):return {"id":name,"color":color,"roughness":.7,"metallic":0.,"texture":surface}
 def box(name,material,pos,size):return {"name":name,"shape":"box","position":pos,"size":size,"rotation":[0.,0.,0.],"material":material,"bevel":0.}
 r={"name":"cabinet","materials":[mat("outer_mat","stone",[.4,.4,.4]),mat("keep_mat","wood",[.4,.2,.1]),mat("cap_mat","metal",[.2,.3,.4]),mat("other_mat","fabric",[.1,.4,.2])],"parts":[box("outer","outer_mat",[0,0,.1],[.8,.6,.2]),box("kept","keep_mat",[0,0,.2],[.4,.3,.2]),box("cap","cap_mat",[0,0,.4],[.3,.2,.1]),box("other","other_mat",[3,0,.2],[.5,.4,.2])]}
 d,b=parse(build(r));q=math.sin(.35);d["nodes"][0].update(children=[1],translation=[.5,.2,.3],rotation=[0,q,0,math.cos(.35)],scale=[1.2,.8,1.4]);d["nodes"][1]["children"]=[2];d["scenes"][0]["nodes"]=[0,3]
 f["cabinet.glb"]=pack(d,b);return f
FILES=files()
CASES=[(Q1,"layout.glb","cargo_group",{"cargo","lid"},{"parent","cargo_group"},(12,36)),(Q2,"cabinet.glb","kept",{"kept","cap"},{"outer"},(12,36))]
HOLDS=[Q1.replace("layout.glb",n) for n in ("duplicate.glb","animation.glb","orphan.glb","shared.glb","missing.glb")]+[Q1.replace("layout.glb","whole.glb").replace("cargo_group","whole"),Q1.replace("cargo_group","unknown")]
def attrs(doc,b,node):
 p=doc["meshes"][node["mesh"]]["primitives"][0];result={}
 for name,i in p["attributes"].items():
  a=doc["accessors"][i];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0);step=int(a["type"][-1])*4
  result[name]=hashlib.sha256(b"".join(b[start+j*v.get("byteStride",step):start+j*v.get("byteStride",step)+step] for j in range(a["count"]))).hexdigest()
 m=copy.deepcopy(doc["materials"][p["material"]]);pbr=m.get("pbrMetallicRoughness",{})
 if "baseColorTexture" in pbr:
  im=doc["images"][doc["textures"][pbr.pop("baseColorTexture")["index"]]["source"]];v=doc["bufferViews"][im["bufferView"]];img=b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]];result["image"]=hashlib.sha256(img).hexdigest()
 result["material"]=m;return result
def verify(blob,case):
 _,name,selected,meshes,empties,indices=case;src=FILES[name];old,b=parse(src)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"};raw=z.read("model.glb");doc,new=parse(raw);r=json.loads(z.read("report.json"));assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 assert {p["name"] for p in doc["nodes"] if "mesh" in p}==meshes and {p["name"] for p in doc["nodes"] if "mesh" not in p}==empties
 assert len(doc["meshes"])==len(meshes) and len(raw)<len(src)
 if name=="cabinet.glb":assert {m["name"] for m in doc["materials"]}=={"keep_mat","cap_mat"} and len(doc["images"])==2
 oldnodes={p["name"]:p for p in old["nodes"]}
 for p in doc["nodes"]:
  op=oldnodes[p["name"]]
  for k in ("matrix","translation","rotation","scale"):assert p.get(k)==op.get(k)
  if "mesh" in p:assert attrs(doc,new,p)==attrs(old,b,op)
 a=[];c=[];inspect(lambda i,n:src[i:i+n],len(src),triangles=a);inspect(lambda i,n:raw[i:i+n],len(raw),triangles=c)
 assert a[indices[0]:indices[1]]==c and r["triangles"]==24 and r["scene_triangles_before"]==48 and r["node"]==selected and r["ancestor_transform_nodes"]==1
 assert hashlib.sha256(src).hexdigest()==r["source_sha256"] and hashlib.sha256(raw).hexdigest()==r["output_sha256"]
 return r
