"""Actual model/part preservation and explicit descendant removal."""
import hashlib
from lift_support_fixture069 import contents,TABLE,STAND
from append_part_fixture069 import OFFSET,UP,ROW
import io,zipfile,struct,copy
from glb_texture_reduce_fixture065 import parse
def signature(archive):
 with zipfile.ZipFile(io.BytesIO(archive)) as z:doc,b=parse(z.read("model.glb"))
 o={}
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];attrs={}
  for key,width in (("POSITION",12),("NORMAL",12),("TEXCOORD_0",8)):
   a=doc["accessors"][p["attributes"][key]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0);attrs[key]=hashlib.sha256(b"".join(b[start+i*v["byteStride"]:start+i*v["byteStride"]+width] for i in range(a["count"]))).hexdigest()
  pbr=copy.deepcopy(doc["materials"][p["material"]]["pbrMetallicRoughness"]);img=None
  if "baseColorTexture" in pbr:
   v=doc["bufferViews"][doc["images"][doc["textures"][pbr.pop("baseColorTexture")["index"]]["source"]]["bufferView"]];img=hashlib.sha256(b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]).hexdigest()
  o[node["name"]]=(attrs,pbr,img)
 return o
DEEP="Usuń część deska wraz z elementami na niej z modelu"
SECOND="Zbuduj model 3D według wymiarów: box podstawa 80x50x4 cm na 20/10/0 cm kolor #784c29; box lewy 10x12x8 cm na 4/10/4 cm kolor #333333; box koncowka 6x8x3 cm na 4/10/12 cm kolor #ffff00; box prawy 10x12x8 cm na 36/10/4 cm kolor #335599"
EDIT="Odłącz zespół lewy wraz z częściami na nim"
SHARED="Usuń część boki_1 wraz z elementami na niej"
ALL="Usuń część podstawa wraz z elementami na niej"
LEAF="Usuń część prawy wraz z elementami na niej"
def verify(old,new,case):
 ar,a,ab=contents(old);br,b,bb=contents(new);assert ab!=bb
 gone={"deska","bolec"} if case=="deep" else {"lewy","koncowka"};assert set(a)-set(b)==gone and set(b)==set(a)-gone
 sig1=signature(old);sig2=signature(new);assert all(sig1[k]==v for k,v in sig2.items())
 kept=[(i,p) for i,p in enumerate(ar["parts"]) if p["name"] not in gone]
 for j,(i,p) in enumerate(kept):
  q=br["parts"][j];assert q.get("uv_phase_index",j)==p.get("uv_phase_index",i);assert {k:v for k,v in q.items() if k!="uv_phase_index"}=={k:v for k,v in p.items() if k!="uv_phase_index"}
 used={p["material"] for p in br["parts"]};assert br["materials"]==[m for m in ar["materials"] if m["id"] in used]
 root="deska" if case=="deep" else "lewy"
 return {"root":root,"removed":[p["name"] for p in ar["parts"] if p["name"] in gone],"retained":[p["name"] for p in br["parts"]],"artifact_sha256":hashlib.sha256(new).hexdigest()}
