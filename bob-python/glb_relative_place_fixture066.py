"""Nested rotated/nonuniform scene; independent known bounds from explicit source shapes."""
import copy,io,json,struct,zipfile,math,hashlib
from sketch_glb060 import build
from glb_pbr_bind_fixture065 import parse
from glb_scene060 import inspect
Q="Ustaw obiekt cargo_group nad obiektem base w GLB layout.glb, odstep 5 cm"
BAD=Q.replace("layout.glb","obstacle.glb")
def make():
 mat={"id":"mat","color":[.35,.2,.08],"roughness":.7,"metallic":0.,"texture":"wood"}
 def box(name,pos,size):return {"name":name,"shape":"box","position":pos,"size":size,"rotation":[0.,0.,0.],"material":"mat","bevel":0.}
 r={"name":"layout","materials":[mat],"parts":[box("base",[0,0,.1],[1,1,.2]),box("cargo",[0,0,.15],[.3,.4,.3]),box("lid",[0,0,.35],[.35,.45,.1]),box("obstacle",[3,0,.3],[.2,.2,.6])]}
 doc,bin=parse(build(r))
 # The original recipe meshes are local; cargo group is nested beneath a
 # rotated, nonuniformly scaled parent. Moving the group must not move this parent or obstacle.
 q=math.sqrt(.5)
 doc["nodes"] += [{"name":"cargo_group","children":[1,2]},{"name":"parent","children":[4],"translation":[2,0,0],"rotation":[0,q,0,q],"scale":[2,1.5,.5]}]
 doc["scenes"][0]["nodes"]=[0,5,3]
 def pack(d):
  js=json.dumps(d,separators=(",",":")).encode();js+=b" "*((-len(js))%4)
  return struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(bin),len(js),b"JSON")+js+struct.pack("<I4s",len(bin),b"BIN\0")+bin
 bad=copy.deepcopy(doc);bad["nodes"][3]["translation"]=[-3,0,0]
 dup=copy.deepcopy(doc);dup["nodes"][3]["name"]="base"
 return {"layout.glb":pack(doc),"obstacle.glb":pack(bad),"duplicate.glb":pack(dup)}
FILES=make()
def verify(blob,source=None):
 source=FILES["layout.glb"] if source is None else source
 orig,bin=parse(source)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  result=z.read("model.glb");doc,new=parse(result);r=json.loads(z.read("report.json"))
 assert bin==new
 assert doc["nodes"][4]["translation"]
 local=doc["nodes"][4].pop("translation");assert all(abs(a-b)<1e-6 for a,b in zip(local,(0,1/6,-4)))
 assert doc==orig
 assert r["moved_triangles"]==24 and r["scene_triangles"]==48 and r["world_axis"]=="Y" and r["axis_sign"]==1
 assert abs(r["gap_m"]-.05)<1e-7
 assert all(abs(a-b)<1e-6 for a,b in zip(r["world_delta_m"],(-2,.25,0)))
 assert hashlib.sha256(source).hexdigest()==r["source_sha256"] and hashlib.sha256(result).hexdigest()==r["output_sha256"]
 assert hashlib.sha256(bin).hexdigest()==r["bin_sha256"]
 # independent actual triangle slices in preorder as defined by fixture.
 before=[];after=[];inspect(lambda i,n:source[i:i+n],len(source),triangles=before);inspect(lambda i,n:result[i:i+n],len(result),triangles=after)
 for i,(a,b) in enumerate(zip(before,after)):
  dd=(-2,.25,0) if 12<=i<36 else (0,0,0)
  assert all(abs(p[k]+dd[k]-q[k])<1e-6 for p,q in zip(a,b) for k in range(3))
 return r
