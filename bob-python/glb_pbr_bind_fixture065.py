"""Public synthetic texture transfer fixture; independent archive/GLB checks."""
import io,json,struct,hashlib,zipfile
from sketch_glb060 import build
from material_jobs import png_bytes
Q="Naloz PBR basecolor color.png normal normal.png ORM orm.png na material paint w modelu prop.glb"
BAD=Q.replace("material paint","material missing")
def fixtures():
 mats=[{"id":"paint","color":[.1,.2,.3],"roughness":.5,"metallic":0.,"texture":"solid"},{"id":"other","color":[.3,.3,.3],"roughness":.7,"metallic":0.,"texture":"solid"}]
 parts=[{"name":"plate","shape":"box","position":[0,0,.2],"size":[.6,.4,.4],"rotation":[0.,0.,0.],"material":"paint","bevel":0.},{"name":"back","shape":"box","position":[.4,0,.2],"size":[.2,.4,.4],"rotation":[0.,0.,0.],"material":"other","bevel":0.}]
 def png(color):return png_bytes(8,8,bytes(color)*64,3)
 return {"prop.glb":build({"name":"prop","materials":mats,"parts":parts}),"color.png":png((180,40,20)),"normal.png":png((128,128,255)),"orm.png":png((255,90,30))}
def parse(raw):
 magic,v,l,n,t=struct.unpack_from("<4sIII4s",raw)
 assert magic==b"glTF" and v==2 and l==len(raw) and t==b"JSON"
 doc=json.loads(raw[20:20+n])
 size,k=struct.unpack_from("<I4s",raw,20+n);assert k==b"BIN\0" and size==len(raw)-28-n
 return doc,raw[28+n:]
def verify(archive,source=None):
 source=fixtures() if source is None else source
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  report=json.loads(z.read("report.json"));old,original=parse(source["prop.glb"]);doc,data=parse(z.read("model.glb"))
 assert data[:len(original)]==original
 for k in ("accessors","meshes","nodes","scenes"):assert doc[k]==old[k]
 assert doc["materials"][1]==old["materials"][1]
 mat=doc["materials"][0];p=mat["pbrMetallicRoughness"]
 assert p["baseColorFactor"]==[1,1,1,1] and p["metallicFactor"]==p["roughnessFactor"]==1
 indices=[p["baseColorTexture"]["index"],mat["normalTexture"]["index"],p["metallicRoughnessTexture"]["index"]]
 assert mat["occlusionTexture"]["index"]==indices[2]
 assert mat["normalTexture"]["scale"]==mat["occlusionTexture"]["strength"]==1
 for name,tid in zip(("color.png","normal.png","orm.png"),indices):
  img=doc["images"][doc["textures"][tid]["source"]];view=doc["bufferViews"][img["bufferView"]];start=view["byteOffset"];length=view["byteLength"]
  assert img["mimeType"]=="image/png" and view["buffer"]==0 and start%4==0
  assert data[start:start+length]==source[name]
 assert report["source_sha256"]==hashlib.sha256(source["prop.glb"]).hexdigest()
 assert report["original_bin_prefix_sha256"]==hashlib.sha256(original).hexdigest()
 assert report["material"]=="paint" and report["texture_size"]==[8,8] and report["triangles"]==24 and report["preview"]=="basecolor_uv0"
 return report
