"""Verify actual exported GLB geometry and moved geometry/material."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"bob-python"),str(ROOT/"bob-python/tests")]
from test_sketch_glb060 import verify
def check(path):
    doc,summary=verify(Path(path).read_bytes())
    names=[n["name"] for n in doc["nodes"]]
    assert names==["podstawa","slupek","prawy"],names
    centers={}
    for mesh in doc["meshes"]:
        p=mesh["primitives"][0];a=doc["accessors"][p["attributes"]["POSITION"]]
        centers[mesh["name"]]=[(x+y)/2 for x,y in zip(a["min"],a["max"])]
    for name,expected in (("slupek",[0,.22,0]),("prawy",[.24,.22,.1])):
        assert all(abs(a-b)<1e-6 for a,b in zip(centers[name],expected)),centers
    assert len({m["primitives"][0]["material"] for m in doc["meshes"]})==1
    return {"names":names,"centers":centers,"bounds":summary}
if __name__=="__main__":print(json.dumps(check(sys.argv[1]),ensure_ascii=False))
