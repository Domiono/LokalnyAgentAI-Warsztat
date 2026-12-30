import base64,tempfile,unittest,struct,json,collections
from pathlib import Path
from silhouette_fixture060 import ring,diagonal
from silhouette_glb060 import build,grid,request
from test_sketch_glb060 import verify,parse
from gui import State
from agent import Workspace,Memory
from test_photo_reopen054 import NoModel
class TestSilhouette(unittest.TestCase):
 def test_hole_and_manifold(self):
    raw=ring();g,im,info=build(raw,.6,.03);doc,bounds=verify(g)
    self.assertEqual((info["w"],info["h"],info["faces"]),(8,6,240));self.assertAlmostEqual(info["height"],.45)
    self.assertIn("0.600 × 0.450 × 0.030",bounds)
    d,b=parse(g);edges=collections.Counter();vol=0
    for p in d["meshes"][0]["primitives"]:
        a=d["accessors"][p["attributes"]["POSITION"]];v=d["bufferViews"][a["bufferView"]]
        records=list(struct.iter_unpack("<8f",b[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]))
        for i in range(0,len(records),3):
            corners=[tuple(round(x,6) for x in r[:3]) for r in records[i:i+3]]
            for j in range(3):edges[tuple(sorted((corners[j],corners[(j+1)%3])))]+=1
            q,r,s=corners;cross=(r[1]*s[2]-r[2]*s[1],r[2]*s[0]-r[0]*s[2],r[0]*s[1]-r[1]*s[0])
            vol+=sum(x*y for x,y in zip(q,cross))/6
    self.assertEqual(set(edges.values()),{2})
    self.assertAlmostEqual(vol,40*(.6/8)*(.45/6)*.03,places=7)
 def test_invalid(self):
    for raw,width,depth in [(diagonal(),.6,.03),(ring(),.01,.03),(ring(),.6,0),(b"bad",.6,.03)]:
        with self.assertRaises((ValueError,TypeError)):build(raw,width,depth)
    self.assertIsNone(request("Wyświetl znak.png"))
 def test_chat_and_guard(self):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t)/"Znak.png";raw=ring();p.write_bytes(raw)
        s=State(Workspace(Path(t)),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
        q="Wytłocz sylwetkę z pliku Znak.png szerokość 60 cm grubość 3 cm"
        out=s.chat.send(q);self.assertIn("Wytłoczenie płaskiej sylwetki",out["answer"]);self.assertTrue(out["history"][-1]["silhouette_glb"])
        r=s.action("chat_silhouette_glb",{});verify(base64.b64decode(r["data"]));self.assertEqual(p.read_bytes(),raw)
        p.write_bytes(diagonal())
        with self.assertRaises(ValueError):s.action("chat_silhouette_glb",{})
