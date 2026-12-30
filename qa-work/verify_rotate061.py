"""Verify actual exported GLB rotated box geometry, height and unchanged centers."""
import sys,json,math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"bob-python"),str(ROOT/"bob-python/tests")]
from test_sketch_glb060 import verify
def check(path):
    doc,summary=verify(Path(path).read_bytes())
    names=[n["name"] for n in doc["nodes"]]
    assert names==["podstawa","deska"],names
    m=doc["meshes"][1];a=doc["accessors"][m["primitives"][0]["attributes"]["POSITION"]]
    sz=[y-x for x,y in zip(a["min"],a["max"])]
    assert abs(sz[0]-.4/math.sqrt(2))<1e-6 and abs(sz[2]-.4/math.sqrt(2))<1e-6 and abs(sz[1]-.05)<1e-6,sz
    assert abs(a["min"][1]-.02)<1e-6 and abs(a["max"][1]-.07)<1e-6
    base=doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]
    assert all(abs(v-e)<1e-6 for v,e in zip(base["min"],[-.4,0,-.4]))
    assert all(abs(v-e)<1e-6 for v,e in zip(base["max"],[.4,.02,.4]))
    return {"names":names,"rotated_size":sz,"bounds":summary}
if __name__=="__main__":print(json.dumps(check(sys.argv[1]),ensure_ascii=False))
