"""Synthetic original relief, source generated with included Blender fixture script."""
import io,json,hashlib,zipfile
from pathlib import Path
from glb_pbr_bind_fixture065 import parse
from glb_scene060 import inspect
Q="Przygotuj LOD modelu GLB relief.glb do 200 trojkatow"
LOW=Q.replace("200","4")
LOAD="Wczytaj zadanie LOD z pliku lod.zip"
BAD=Q.replace("relief.glb","invalid.glb")
INVALID=LOAD.replace("lod.zip","invalid.zip")
FILES={"relief.glb":(Path(__file__).parent/"tests"/"fixtures"/"lod-relief067.glb").read_bytes(),"invalid.glb":b"invalid"}
def verify_bundle(blob,expected=FILES["relief.glb"]):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert set(z.namelist())=={"model.glb","lod.json","preview.png"} and z.testzip() is None
  assert z.read("model.glb")==expected and z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  r=json.loads(z.read("lod.json"));assert r["source_sha256"]==hashlib.sha256(expected).hexdigest() and r["target"] in (4,200)
  return r
def tamper(blob):
 out=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(blob)) as z,zipfile.ZipFile(out,"w") as w:
  for name in z.namelist():
   if name=="lod.json":r=json.loads(z.read(name));r["source_sha256"]="0"*64;w.writestr(name,json.dumps(r))
   else:w.writestr(name,z.read(name))
 return out.getvalue()
def verify_result(blob):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","report.json"} and z.testzip() is None
  raw=z.read("model.glb");r=json.loads(z.read("report.json"));assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
 def signature(raw):
  d,b=parse(raw);m=d["materials"][0];idx=m["pbrMetallicRoughness"]["baseColorTexture"]["index"];im=d["images"][d["textures"][idx]["source"]];v=d["bufferViews"][im["bufferView"]];start=v.get("byteOffset",0)
  return m,b[start:start+v["byteLength"]]
 assert signature(raw)==signature(FILES["relief.glb"])
 tris=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris)
 assert 4<=len(tris)<=200<800 and r["triangles_after"]==len(tris) and r["triangles_before"]==800
 assert r["sample_count"]==7*(800+len(tris)) and r["output_sha256"]==hashlib.sha256(raw).hexdigest() and r["material_and_texture_bytes_preserved"] is True
 assert r["max_sample_surface_distance_relative"]<=.02 and r["bounds_change_relative"]<=.01 and r["max_uv_distance"]<=.05
 return r
