"""Public synthetic material transport, and validator for real provider output."""
import base64,zlib,io,json,zipfile,hashlib
from material_jobs import png_bytes
from jpeg_info056 import inspect_stream
from png_alpha056 import decode
Q="Pobierz material ambientCG Concrete034"
BAD="Pobierz material ambientCG NonexistentBob066"
JPG=zlib.decompress(base64.b64decode("eJztzjsOwjAMBmA7j76StElJSmcmbsGAVAkOx5kYuAISj4WbhISNdmJF/uLJ+m0n3uIL7HE6TIAIgOlBfMIeOGO5EpFKVlIKIZuyLCrdaK0apUzbW9O6Vik7WLfyIQTdrcfBj70PPi9BnmaErKWsvVHG/yyewVUMBHDcAHPIHcYLhM9Xv8jU9nbehRzGRbjIYbcMP0BzTGe4gx2c2HU7TxBCCCGEEEL+VRfvb16LH9w="))
PNG=png_bytes(16,16,bytes([80,100,120])*256,3)
def fixture(extra=None,missing=False):
 a=io.BytesIO()
 with zipfile.ZipFile(a,"w",zipfile.ZIP_DEFLATED) as z:
  for role in ("Color","NormalGL","Roughness","Displacement","NormalDX"):
   if missing and role=="NormalGL":continue
   z.writestr("Concrete034_1K-JPG_"+role+".jpg",JPG)
  z.writestr("Concrete034.png",PNG);z.writestr("Concrete034_1K-JPG.blend",b"unsafe bundled file must not be copied")
  if extra:z.writestr(extra,b"untrusted")
 raw=a.getvalue();url="https://ambientcg.com/get?file=Concrete034_1K-JPG.zip"
 meta={"foundAssets":[{"assetId":"Concrete034","dataType":"Material","creationMethod":"PBRApproximated","downloadFolders":{"default":{"downloadFiletypeCategories":{"zip":{"downloads":[{"attribute":"1K-JPG","fileName":"Concrete034_1K-JPG.zip","size":len(raw),"downloadLink":url}]}}}}}]}
 return json.dumps(meta).encode(),raw
def transport(url,asset,stage,cap):
 meta,raw=fixture()
 if asset!="Concrete034":return b'{"foundAssets":[]}'
 return meta if stage=="meta" else raw
def verify(data,synthetic=False):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert z.testzip() is None
  report=json.loads(z.read("report.json"));names=set(z.namelist());assert names=={"preview.png","report.json"}|{m["name"] for m in report["maps"]}
  assert {"basecolor.jpg","normal_gl.jpg","roughness.jpg"}<=names
  assert names<={"basecolor.jpg","normal_gl.jpg","roughness.jpg","height.jpg","metallic.jpg","ao.jpg","opacity.jpg","preview.png","report.json"}
  assert report["provider"]=="ambientCG" and report["asset"]=="Concrete034" and report["license"]=="CC0" and report["source"]=="https://ambientcg.com/a/Concrete034"
  w,h=report["dimensions_px"];assert max(w,h)==1024 and min(w,h)>=16
  for m in report["maps"]:
   b=z.read(m["name"]);assert hashlib.sha256(b).hexdigest()==m["sha256"]
   assert inspect_stream(io.BytesIO(b))[:3]==(w,h,8) and b.endswith(b"\xff\xd9")
   if synthetic:assert b==JPG
  p=z.read("preview.png");assert decode(p)[0]>0
  if synthetic:assert p==PNG
 return report
