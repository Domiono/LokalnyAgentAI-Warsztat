"""Cross-platform actual prior/new geometry revisions and exact unchanged material."""
import hashlib,io,json,zipfile
from unittest.mock import patch
from glb_texture_reduce_fixture065 import parse
import rounded_box_fixture069 as box,arch_curve_fixture069 as arch,helix_ribbon_fixture069 as helix,elbow_curve_fixture069 as elbow,hollow_loft_fixture069 as loft
import perforated_panel_fixture069 as panel
CASES=[
 ("box-radius",box.Q1,"Zmień promień narożników na 12 cm","box","stone",(.6,.4,.35,.12,.03,.05)),
 ("box-floor",None,"Zmień grubość dna na 7 cm","box","stone",(.6,.4,.35,.12,.03,.07)),
 ("arch-wall",arch.Q1,"Zmień grubość promieniową na 25 cm","arch","stone",(1.,1.2,.25,.3)),
 ("helix-rise",helix.Q1,"Zmień wznios na 140 cm","helix","metal",(.5,.4,450.,1.4,.08)),
 ("elbow-angle",elbow.Q1,"Zmień kąt zgięcia na 120 stopni","elbow","metal",(.4,.25,.03,.8,120.)),
 ("loft-section",loft.Q1,"Zmień światło przekroju 2 na 45x35 cm","loft","metal",(.03,[(0,.6,.4,0,0),(.5,.45,.35,.1,.05),(.9,.2,.2,.15,.1)])),
 ("loft-center",None,"Zmień środek przekroju 3 na 5/15 cm","loft","metal",(.03,[(0,.6,.4,0,0),(.5,.45,.35,.1,.05),(.9,.2,.2,.05,.15)])),
 ("panel-diameter",panel.Q1,"Zmień średnicę otworów na 13 cm","panel","metal",(1.,.6,.03,5,3,.13)),
 ("panel-thickness",None,"Zmień grubość płyty na 4 cm","panel","metal",(1.,.6,.04,5,3,.13)),
]
BAD_INCOMPATIBLE="Zmień grubość dna na 7 cm"
BAD_RADIUS="Zmień promień narożników na 25 cm"
BAD_STALE="Zmień promień narożników na 12 cm"
M={"box":box,"arch":arch,"helix":helix,"elbow":elbow,"loft":loft,"panel":panel}
def verify(before,after,case):
 label,source,q,kind,mat,p=case;module=M[kind]
 with patch.dict(module.PARAMS,{mat:p}):module.verify(after,mat)
 def content(blob):
  with zipfile.ZipFile(io.BytesIO(blob)) as z:
   raw=z.read("model.glb");doc,b=parse(raw);r=json.loads(z.read("report.json"));m=doc["materials"][0]["pbrMetallicRoughness"];img=None
   if "images" in doc:
    v=doc["bufferViews"][doc["images"][doc["textures"][m["baseColorTexture"]["index"]]["source"]]["bufferView"]];img=b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]
   return raw,m,img,r
 a,am,ai,ar=content(before);b,bm,bi,br=content(after);assert a!=b and am==bm and ai==bi and ar["material"]==br["material"]==mat
 return {"artifact_sha256":hashlib.sha256(after).hexdigest(),"previous_artifact_sha256":hashlib.sha256(before).hexdigest(),"shape":kind}
