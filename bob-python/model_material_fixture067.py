"""Actual local chair and mixed table material audits, independent source geometry comparison."""
import copy,io,json,hashlib,zipfile,struct
from glb_pbr_bind_fixture065 import parse
from png_alpha056 import decode
from sketch_glb060 import texture
BASE="zrob model 3d krzesla 50x55x92 cm"
Q="zrób całe drewniane krzesło"
Q2="zrób model krzesła drewnianego 3d"
ASCII=Q.translate(str.maketrans({"ó":"o","ł":"l"}))
ASCII2=Q2.translate(str.maketrans({"ó":"o","ł":"l"}))
EDIT_WOOD="Zmień je na całe z drewna, bez zmiany wymiarów."
ASCII_EDIT_WOOD="Zmien je na cale z drewna, bez zmiany wymiarow."
EDIT_METAL="Zmien krzeslo na metalowe"
STALE="Zmien je na cale z drewna"
TABLE="Zrob metalowy stol z drewnianym blatem 100x60x75 cm"
TABLE2="Zrob drewniany stol z metalowymi nogami"
BAD="Zrob drewniana szafke z metalowymi nogami"
def load(blob):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  doc,bin=parse(z.read("model.glb"));r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 return r,doc,bin,report
def geometry(r):return [{k:v for k,v in x.items() if k!="material"} for x in r["parts"]]
def verify(blob,which,prior=None):
 r,doc,bin,report=load(blob);audit=report["material_audit"];parts={p["name"]:p for p in r["parts"]};mats={m["id"]:m for m in r["materials"]}
 if prior is not None:
  old,od,ob,orp=load(prior);assert geometry(old)==geometry(r) and report["dimensions_m"]==orp["dimensions_m"] and report["triangles"]==orp["triangles"]
  def positions(d,b):
   out={}
   for node in d["nodes"]:
    p=d["meshes"][node["mesh"]]["primitives"][0];a=d["accessors"][p["attributes"]["POSITION"]];v=d["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
    out[node["name"]]=[b[start+i*v["byteStride"]:start+i*v["byteStride"]+24] for i in range(a["count"])]
   return out
  assert positions(od,ob)==positions(doc,bin)
 assert set(audit)==set(parts)
 seen={}
 for node in doc["nodes"]:
  name=node["name"];p=parts[name];prim=doc["meshes"][node["mesh"]]["primitives"][0];mat=doc["materials"][prim["material"]];expected=mats[p["material"]];pr=mat["pbrMetallicRoughness"]
  image=doc["images"][doc["textures"][pr["baseColorTexture"]["index"]]["source"]];view=doc["bufferViews"][image["bufferView"]];start=view["byteOffset"];blob=bin[start:start+view["byteLength"]];w,h,c,pix,*_=decode(blob)
  assert (w,h,c)==(128,128,3) and len(set(pix))>10
  assert mat["name"]==expected["id"] and pr["metallicFactor"]==expected["metallic"] and pr["roughnessFactor"]==expected["roughness"]
  assert hashlib.sha256(blob).hexdigest()==audit[name]["texture_sha256"] and audit[name]["surface"]==expected["texture"]
  seen[name]=expected["texture"]
  assert pr["metallicFactor"]==(.65 if expected["texture"]=="metal" else 0)
 if which in ("chair","chair_default","chair_metal"):
  assert r["name"]=="chair" and len(parts)==8 and set(seen.values())==({"metal"} if which=="chair_metal" else {"wood"}) and len(doc["images"])==1
  assert all(abs(a-b)<1e-6 for a,b in zip(report["dimensions_m"],(.5,.92,.55) if which!="chair_default" else (.46,.85,.52)))
 elif which=="table_metal":
  assert r["name"]=="table" and seen["top"]=="wood" and all(v=="metal" for k,v in seen.items() if k!="top") and len(doc["images"])==2
 else:
  assert r["name"]=="table" and seen["top"]=="wood" and all(v==("metal" if k.startswith(("leg_","center_leg_")) else "wood") for k,v in seen.items()) and len(doc["images"])==2
 return report
