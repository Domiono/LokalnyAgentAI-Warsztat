import hashlib,io,json,zipfile
from glb_scene060 import inspect
def h(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def receipt(anchor,case,roots,project):
 spec=case["receipt"];goal=roots[spec["root"]]
 assert anchor and anchor["kind"]=="interrupted_generation" and set(anchor)=={"kind","unmet_goal073"}
 meta=anchor["unmet_goal073"]
 assert set(meta)=={"project","goal_sha","turn_sha","status","depth"}
 assert meta=={"project":project,"goal_sha":h(goal),"turn_sha":h(case["text"]),"status":spec["status"],"depth":spec["depth"]}
 return goal
def artifact(raw,case):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert z.testzip() is None and set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"}
  glb=z.read("model.glb");recipe=json.loads(z.read("recipe.json"))
  metrics={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metrics)
  assert recipe["name"]==case["artifact"]["kind"] and metrics["triangles"]==case["artifact"]["triangles"]
  assert all(abs(a-b)<0.00001 for a,b in zip(metrics["dims"],case["artifact"]["dims"]))
  return {"glb_sha":hashlib.sha256(glb).hexdigest(),"zip_sha":hashlib.sha256(raw).hexdigest(),"triangles":metrics["triangles"],"dims":metrics["dims"]}
