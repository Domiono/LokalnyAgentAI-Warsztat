"""Independent actual GLB byte comparisons for named part/group material changes."""
import hashlib,io,json,zipfile,struct
from glb_texture_reduce_fixture065 import parse
from constraint_scene_fixture069 import Q1 as TABLE,Q2 as STAND
WOOD="Zmień tylko boki na drewno"
COLOR="Zmień kolor części ozdoba na czerwony"
STONE="Zmień materiał części boki_1 na kamień, zachowaj resztę"
LEGS="Zmień kolor grupy noga na czarny"
UNKNOWN="Zmień materiał części brak na drewno"
SAME="Zmień tylko boki na metal"
STALE="Zmień tylko boki na drewno"
def decode_archive(blob):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  recipe=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"));doc,b=parse(z.read("model.glb"))
 sig={}
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];mat=doc["materials"][p["material"]];pbr=mat["pbrMetallicRoughness"];attrs={}
  for k,width in (("POSITION",12),("NORMAL",12),("TEXCOORD_0",8)):
   a=doc["accessors"][p["attributes"][k]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
   attrs[k]=b"".join(b[start+i*v["byteStride"]:start+i*v["byteStride"]+width] for i in range(a["count"]))
  image=None
  if "baseColorTexture" in pbr:
   im=doc["images"][doc["textures"][pbr["baseColorTexture"]["index"]]["source"]];view=doc["bufferViews"][im["bufferView"]];image=b[view["byteOffset"]:view["byteOffset"]+view["byteLength"]]
  appearance={k:v for k,v in pbr.items() if k!="baseColorTexture"};sig[node["name"]]=(attrs,appearance,image,mat["name"])
 return recipe,report,sig
def verify(before,after,case):
 ar,ap,a=decode_archive(before);br,bp,b=decode_archive(after)
 assert ar["name"]==br["name"] and ap["dimensions_m"]==bp["dimensions_m"] and ap["triangles"]==bp["triangles"] and set(a)==set(b)
 assert [{k:v for k,v in x.items() if k!="material"} for x in ar["parts"]]==[{k:v for k,v in x.items() if k!="material"} for x in br["parts"]]
 materials={x["id"]:x for x in br["materials"]}
 if case=="wood":selected={"boki_1","boki_2"};surface="wood";col=[.31,.16,.07]
 elif case=="color":selected={"ozdoba"};surface="metal";col=[0.4969329950608704,0.0295568344378088,0.0295568344378088] # rgb bb3030
 elif case=="stone":selected={"boki_1"};surface="stone";col=[.45,.43,.4]
 else:selected={n for n in a if n.startswith("noga_")};surface="wood";col=[0.008568125618069307]*3
 for n,x in a.items():
  y=b[n];assert x[0]["POSITION"]==y[0]["POSITION"] and x[0]["NORMAL"]==y[0]["NORMAL"]
  if n not in selected:assert x==y,n
  else:
   m=materials[y[3]];assert m["texture"]==surface and all(abs(v-e)<1e-8 for v,e in zip(m["color"],col)),(n,m,col)
   assert y[1]["metallicFactor"]==(.65 if surface=="metal" else 0) and y[1]["roughnessFactor"]==(.4 if surface=="metal" else .72)
   assert x[2]!=y[2] and y[2] is not None
   if case in ("color","legs"):assert x[0]["TEXCOORD_0"]==y[0]["TEXCOORD_0"]
 return {"selected":sorted(selected),"changed":sorted(selected),"artifact_sha256":hashlib.sha256(after).hexdigest(),"triangles":bp["triangles"]}
