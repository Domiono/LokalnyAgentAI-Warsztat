import copy, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import glb_scene060 as g
from glb_scene_fixture060 import DOC,fixture,FILES
import gui
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected local inference")
class TestWorldScene(unittest.TestCase):
 def inspect(self,b):return g.inspect(lambda o,n:b[o:o+n],len(b))
 def test_actual_transformed_and_indexed_positions(self):
  # root translation [2,1,-1], rotated mesh min [1,1,-1] max [2,3,1],
  # second mesh at [6,1,-1], max [7,2,1]; unused vertex excluded.
  s=self.inspect(fixture())
  self.assertIn("6.000 × 2.000 × 2.000 m",s)
  self.assertIn("Minimum XYZ 1.000 × 1.000 × -1.000",s)
  self.assertIn("Instancje siatek 2",s);self.assertIn("przeliczone pozycje 6",s)
 def test_column_major_matrix_equivalent(self):
  d=copy.deepcopy(DOC)
  d["nodes"][1]={"mesh":0,"matrix":[0,2,0,0,-1,0,0,0,0,0,1,0,0,0,0,1]}
  self.assertEqual(self.inspect(fixture(d)),self.inspect(fixture()))
 def test_indices_out_of_range(self):
  from glb_scene_fixture060 import DATA
  bad=DATA[:-4]+bytes([0,1,99,0])
  with self.assertRaises(ValueError):self.inspect(fixture(data=bad))
 def test_malformed_and_animated_rejected(self):
  for change in (lambda d:d["nodes"][0].update(children=[0]),lambda d:d["nodes"][1].update(skin=0),lambda d:d["meshes"][0]["primitives"][0].update(targets=[]),lambda d:d.pop("scene"),lambda d:d["nodes"][1].update(scale=[float("nan"),1,1])):
   d=copy.deepcopy(DOC);change(d)
   with self.assertRaises((ValueError,TypeError,KeyError,IndexError)):self.inspect(fixture(d))
 def test_actual_chat_request(self):
  with tempfile.TemporaryDirectory() as d:
   for name,data in FILES.items():(Path(d)/name).write_bytes(data)
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch("public_web.read_url",side_effect=AssertionError("network")):
    a=state.action("chat_send",{"text":"Sprawdź wymiary całej sceny GLB w pliku scene.glb"})["answer"]
    self.assertIn("6.000 × 2.000 × 2.000 m",a)
    b=state.action("chat_send",{"text":"Sprawdź wymiary całej sceny GLB w pliku skinned.glb"})["answer"]
    self.assertIn("Nie potwierdziłem",b)
   mem.db.close()
   self.assertEqual((Path(d)/"scene.glb").read_bytes(),FILES["scene.glb"])
