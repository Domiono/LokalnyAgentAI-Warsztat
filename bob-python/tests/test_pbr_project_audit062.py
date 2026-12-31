from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from pbr_project_audit062 import run,request
from pbr_project_fixture062 import FILES,EXPECTED
class ProjectPbr(unittest.TestCase):
 def test_pixels(self):
  with TemporaryDirectory() as td:
   d=Path(td);(d/"material").mkdir()
   for p,b in FILES.items():(d/p).write_bytes(b)
   a=run(SimpleNamespace(root=d),"material")
   for s in EXPECTED:self.assertIn(s,a)
   self.assertEqual(FILES,{p:(d/p).read_bytes() for p in FILES})
   (d/"material/height.png").write_bytes(b"bad")
   with self.assertRaises(ValueError):run(SimpleNamespace(root=d),"material")
 def test_scope(self):
  self.assertEqual(request("Sprawdź materiał PBR w folderze Material"),"Material")
  self.assertEqual(request("Sprawdź materiał PBR w folderze ../other"),"")
