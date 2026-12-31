import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from glb_visual_compare062 import run,request
from glb_visual_compare_fixture062 import FILES,verify
class Compare(unittest.TestCase):
 def test_same_scale(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for p,b in FILES.items():(d/p).write_bytes(b)
   w=SimpleNamespace(root=d)
   png,x,y=run(w,"small.glb","large.glb","front")
   self.assertEqual((x,y),(12,12));verify(png)
   with self.assertRaises(ValueError):run(w,"small.glb","skinned.glb","front")
 def test_request(self):
  self.assertEqual(request("Porównaj wizualnie modele GLB small.glb i large.glb z przodu"),("small.glb","large.glb","front"))
