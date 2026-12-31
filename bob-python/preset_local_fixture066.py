"""Independent actual chair archive checks."""
import io,json,struct,zipfile,math
from glb_pbr_bind_fixture065 import parse
Q="zrób model 3d krzesła"
ASCII="zrob model 3d krzesla"
def verify(blob,expected=(.46,.85,.52)):
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  assert z.read("preview.png").startswith(b"\x89PNG\r\n\x1a\n")
  doc,bin=parse(z.read("model.glb"));r=json.loads(z.read("recipe.json"));report=json.loads(z.read("report.json"))
 assert r["name"]=="chair" and len(doc["meshes"])==len(r["parts"])==8 and len(doc["images"])==2 and report["parts"]==8
 boxes={};triangles=0
 for node in doc["nodes"]:
  p=doc["meshes"][node["mesh"]]["primitives"][0];attrs=p["attributes"];assert "NORMAL" in attrs and "TEXCOORD_0" in attrs
  a=doc["accessors"][attrs["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v.get("byteOffset",0)+a.get("byteOffset",0)
  points=[struct.unpack_from("<3f",bin,start+i*v["byteStride"]) for i in range(a["count"])]
  assert all(math.isfinite(x) for p in points for x in p) and a["count"]%3==0
  b=[[min(p[k] for p in points) for k in range(3)],[max(p[k] for p in points) for k in range(3)]]
  assert all(abs(q-v)<1e-7 for i,row in enumerate(b) for q,v in zip(row,a[("min","max")[i]]))
  boxes[node["name"]]=b;triangles+=len(points)//3
 def close(a,b):return abs(a-b)<1e-6
 assert triangles==report["triangles"] and triangles>96
 lo=[min(b[0][k] for b in boxes.values()) for k in range(3)];hi=[max(b[1][k] for b in boxes.values()) for k in range(3)]
 assert all(close(hi[k]-lo[k],expected[k]) for k in range(3)) and close(lo[1],0)
 assert all(close(hi[k]-lo[k],report["dimensions_m"][k]) for k in range(3))
 seat=boxes["seat"];back=boxes["backrest"]
 for i in range(2):
  foot=boxes[f"front_leg_{i}"];rear=boxes[f"rear_upright_{i}"];apron=boxes[f"side_apron_{i}"]
  assert close(foot[0][1],0) and close(rear[0][1],0) and close(foot[1][1],seat[0][1])
  assert close(rear[1][1],hi[1]) and close(apron[1][1],seat[0][1])
  assert close(seat[0][2],rear[1][2])
  assert close(back[1][1],rear[1][1])
 assert close(back[0][0],boxes["rear_upright_0"][1][0]) and close(back[1][0],boxes["rear_upright_1"][0][0])
 return report
