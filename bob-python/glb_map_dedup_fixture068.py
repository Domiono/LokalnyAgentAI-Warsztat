"""Independent alias/data verification and representative multi-material model."""
import copy,hashlib,io,json,random,zipfile
from sketch_glb060 import build
from glb_texture_reduce_fixture065 import parse,pack,png
Q="Połącz bezstratnie identyczne tekstury w modelu prop.glb"
BAD="Połącz bezstratnie identyczne tekstury w modelu broken.glb"
SAME="Usuń zduplikowane mapy w modelu unique.glb"
def texture(seed):
 r=random.Random(seed);return png(128,128,bytes(r.randrange(25,210) for _ in range(128*128*3)))
def model(blobs=None,types=None):
 mats=[{"id":n,"color":[1.,1.,1.],"roughness":.7,"metallic":0.,"texture":"solid"} for n in ("panel","edge","base")]
 parts=[{"name":n,"shape":"box","position":[i*.75,0,.2],"size":[.6,.4,.4],"rotation":[0.,0.,0.],"material":n,"bevel":0.} for i,n in enumerate(("panel","edge","base"))]
 d,data=parse(build({"name":"prop","materials":mats,"parts":parts}))
 if blobs is None:blobs=[texture(81),texture(81),texture(83),texture(81)]
 if types is None:types=["image/png"]*len(blobs)
 # Retain geometry views only; sketch writes no image when texture='solid' in current profile.
 # Original generated placeholder texture views may remain unused; they are preserved.
 d["images"]=[];d["textures"]=[];d["samplers"]=[{"magFilter":9729,"minFilter":9987,"wrapS":10497,"wrapT":10497},{"magFilter":9728,"minFilter":9728,"wrapS":33071,"wrapT":33071}]
 for i,(raw,typ) in enumerate(zip(blobs,types)):
  data+=b"\0"*((-len(data))%4);v=len(d["bufferViews"])
  d["bufferViews"].append({"buffer":0,"byteOffset":len(data),"byteLength":len(raw)});data+=raw
  d["images"].append({"bufferView":v,"mimeType":typ,"name":"original_alias_"+str(i)});d["textures"].append({"source":i,"sampler":i%2})
 for i,m in enumerate(d["materials"]):
  m["pbrMetallicRoughness"]["baseColorTexture"]={"index":i}
 d["materials"][0]["emissiveTexture"]={"index":3};d["materials"][0]["emissiveFactor"]=[.1,.1,.1]
 return pack(d,data)
def fixtures():
 src=model();d,data=parse(src);broken=copy.deepcopy(d);broken["bufferViews"][broken["images"][1]["bufferView"]]["byteOffset"]=broken["bufferViews"][broken["images"][0]["bufferView"]]["byteOffset"]
 return {"prop.glb":src,"broken.glb":pack(broken,data),"unique.glb":model([texture(i) for i in range(4)])}
def blob(d,data,idx):
 v=d["bufferViews"][idx];s=v.get("byteOffset",0);return data[s:s+v["byteLength"]]
def verify(archive,raw=None):
 raw=fixtures()["prop.glb"] if raw is None else raw
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  out=z.read("model.glb");r=json.loads(z.read("report.json"));old,ob=parse(raw);new,nb=parse(out)
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 for k in ("nodes","scenes","meshes","materials","textures","samplers"):assert old.get(k)==new.get(k)
 for k in ("accessors","images"):
  assert len(old[k])==len(new[k])
  for a,b in zip(old[k],new[k]):
   aa=copy.deepcopy(a);bb=copy.deepcopy(b);v=aa.pop("bufferView");vv=bb.pop("bufferView");assert aa==bb and blob(old,ob,v)==blob(new,nb,vv)
 assert new["images"][0]["bufferView"]==new["images"][1]["bufferView"]==new["images"][3]["bufferView"]!=new["images"][2]["bufferView"]
 assert r["file_before"]==len(raw) and r["file_after"]==len(out) and r["saved_bytes"]==len(raw)-len(out)>0 and r["shared_payloads"]==2
 assert r["image_aliases"]==4 and r["triangles"]==36 and r["all_image_and_accessor_bytes_identical"]
 assert r["source_sha256"]==hashlib.sha256(raw).hexdigest() and r["output_sha256"]==hashlib.sha256(out).hexdigest()
 return r
