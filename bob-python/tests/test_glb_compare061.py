import tempfile,unittest,copy
from pathlib import Path
from glb_compare061 import run,request,BAD
from glb_compare_fixture061 import FILES
from glb_scene_fixture060 import DOC,fixture
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
Q="Porównaj modele GLB przed.glb i po.glb"
class TestGlbCompare(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(request(Q),("przed.glb","po.glb"))
  self.assertIsNone(request("Porównaj archiwa przed.zip i po.zip"))
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   w=Workspace(td)
   a=copy.deepcopy(DOC);a["meshes"][0]["primitives"][0]["mode"]=1;(d/"lines.glb").write_bytes(fixture(a))
   for pair in (("skinned.glb","po.glb"),("lines.glb","po.glb"),("po.glb","po.glb"),("../po.glb","przed.glb")):
    with self.assertRaises((ValueError,OSError)):run(w,*pair)
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   answer=s.chat.send(Q)["answer"]
   self.assertIn("Trójkąty w instancjach (TRIANGLES): 3 → 2 (-33,3%)",answer)
   self.assertIn("Wymiary XYZ: 6.000 × 2.000 × 2.000 → 6.000 × 2.000 × 2.000 m",answer)
   self.assertIn("Instancje siatek: 3 → 2",answer);self.assertIn("Nie oceniam wyglądu",answer)
   self.assertEqual(s.chat.send("Porównaj modele GLB skinned.glb i po.glb")["answer"],BAD)
   self.assertEqual({k:(d/k).read_bytes() for k in FILES},FILES)
if __name__=="__main__":unittest.main()
