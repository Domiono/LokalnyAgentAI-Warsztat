"""Verify actual exported GLB corner placement and original base."""
import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"bob-python"),str(ROOT/"bob-python/tests")]
from test_sketch_glb060 import verify
def check(path):
    doc,summary=verify(Path(path).read_bytes());names=[n["name"] for n in doc["nodes"]]
    assert names==["podstawa","slupek","slupek_2","slupek_3","slupek_4"],names
    centers={}
    for m in doc["meshes"][1:]:
        a=doc["accessors"][m["primitives"][0]["attributes"]["POSITION"]]
        centers[m["name"]]=[(x+y)/2 for x,y in zip(a["min"],a["max"])]
        assert abs(a["min"][1]-.02)<1e-6 and abs(a["max"][1]-.42)<1e-6
    for name,p in zip(names[1:],((-.3,.22,.3),(.3,.22,.3),(-.3,.22,-.3),(.3,.22,-.3))):
        assert all(abs(v-e)<1e-6 for v,e in zip(centers[name],p)),centers
    base=doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    assert all(abs(v-e)<1e-6 for v,e in zip(base["min"],[-.4,0,-.4]))
    assert all(abs(v-e)<1e-6 for v,e in zip(base["max"],[.4,.02,.4]))
    assert len({m["primitives"][0]["material"] for m in doc["meshes"]})==1
    return {"names":names,"centers":centers,"bounds":summary}
if __name__=="__main__":print(json.dumps(check(sys.argv[1]),ensure_ascii=False))
