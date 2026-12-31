"""A textured 3D prop with shared mesh, transformed parent and displaced pivot."""
import io,json,struct,hashlib,zipfile,math
from sketch_glb060 import build
from glb_index_exact065 import pack_raw
from glb_pbr_bind_fixture065 import parse
from glb_scene060 import inspect,matrix,multiply,identity,point
Q="Ustaw punkt obrotu części klapa w modelu obiekt.glb na lewą krawędź"
Q2="Przenieś pivot elementu kopia w modelu obiekt.glb na środek podstawy"
BAD=Q.replace("części klapa","części brak")
DEGEN=Q.replace("obiekt.glb","degeneracja.glb")
SAME="Ustaw punkt obrotu części klapa w modelu gotowy.glb w środku podstawy"
def model(centered=False):
 material={"id":"wood","color":[.31,.16,.07],"roughness":.7,"metallic":0.,"texture":"wood"}
 part={"name":"klapa","shape":"box","position":[0,0,.4] if centered else [.8,0,.7],"size":[1,.12,.8],"rotation":[0.,0.,0.],"material":"wood","bevel":0.}
 raw=build({"name":"prop","materials":[material],"parts":[part]})
 doc,data=parse(raw)
 if not centered:
  angle=math.radians(30)/2
  doc["nodes"]=[{"name":"parent","translation":[.2,.1,.3],"rotation":[0,math.sin(angle),0,math.cos(angle)],"scale":[1.2,1.1,1],"children":[1]},{"name":"klapa","mesh":0},{"name":"kopia","mesh":0,"translation":[2.1,0,0]}]
  doc["scenes"][0]["nodes"]=[0,2]
 return pack_raw(doc,data)
def fixtures():
 raw=model();doc,data=parse(raw);data=bytearray(data);p=doc["meshes"][0]["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v["byteOffset"]+a.get("byteOffset",0);step=v["byteStride"];data[start:start+12]=data[start+step:start+step+12]
 return {"obiekt.glb":raw,"degeneracja.glb":pack_raw(doc,data),"gotowy.glb":model(True)}
CASES=[("left",Q,True),("bottom",Q2,True),("absent",BAD,False),("degenerate",DEGEN,False),("same",SAME,False)]
def world(doc,target):
 stack=[(i,identity()) for i in doc["scenes"][0]["nodes"]]
 while stack:
  i,m=stack.pop();n=doc["nodes"][i];a=multiply(m,matrix(n))
  if i==target:return a
  stack.extend((j,a) for j in n.get("children",[]))
 raise AssertionError
def verify(archive,name,source=None):
 from png_alpha056 import decode
 source=fixtures() if source is None else source
 old,original=parse(source["obiekt.glb"])
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  out=z.read("model.glb");doc,data=parse(out);report=json.loads(z.read("report.json"));preview=z.read("preview.png")
 assert data[:len(original)]==original
 for k in ("accessors","meshes","bufferViews"):assert doc[k][:len(old[k])]==old[k]
 for k in ("materials","images","textures","samplers","scenes"):assert doc.get(k)==old.get(k)
 target=1 if name=="left" else 2;other=2 if target==1 else 1
 assert doc["nodes"][other]==old["nodes"][other] and doc["nodes"][0]==old["nodes"][0] and doc["nodes"][target]["mesh"]!=old["nodes"][target]["mesh"]
 p=doc["meshes"][doc["nodes"][target]["mesh"]]["primitives"][0];o=old["meshes"][0]["primitives"][0]
 assert p["attributes"]["TEXCOORD_0"]==o["attributes"]["TEXCOORD_0"] and p["attributes"]["NORMAL"]==o["attributes"]["NORMAL"] and p["material"]==o["material"]
 a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];off=v["byteOffset"];pos=list(struct.iter_unpack("<3f",data[off:off+v["byteLength"]]))
 delta=report["local_shift_m"];expected=(.3,.7,0) if name=="left" else (.8,.3,0)
 assert all(abs(x-y)<1e-6 for x,y in zip(delta,expected))
 lo=[min(p[i] for p in pos) for i in range(3)];hi=[max(p[i] for p in pos) for i in range(3)]
 if name=="left":assert abs(lo[0])<1e-7 and abs(lo[1]+hi[1])<1e-7 and abs(lo[2]+hi[2])<1e-7
 else:assert abs(lo[1])<1e-7 and abs(lo[0]+hi[0])<1e-7 and abs(lo[2]+hi[2])<1e-7
 expected_world=point(world(old,target),delta);actual_world=point(world(doc,target),(0,0,0));assert all(abs(x-y)<1e-8 for x,y in zip(expected_world,actual_world))
 assert report["new_pivot_world_m"]==list(actual_world) and report["source_sha256"]==hashlib.sha256(source["obiekt.glb"]).hexdigest()
 assert report["output_sha256"]==hashlib.sha256(out).hexdigest() and report["degenerate_triangles"]==0 and report["embedded_images"]==1 and not report["model_invoked"]
 aa=[];bb=[];inspect(lambda i,n:source["obiekt.glb"][i:i+n],len(source["obiekt.glb"]),triangles=aa);inspect(lambda i,n:out[i:i+n],len(out),triangles=bb)
 assert len(aa)==len(bb)==24;err=max(abs(x-y) for a,b in zip(aa,bb) for v,w in zip(a,b) for x,y in zip(v,w));assert err<=1e-5 and abs(report["max_world_geometry_error_m"]-err)<1e-8
 assert decode(preview)[:2]==(256,256)
 return report
