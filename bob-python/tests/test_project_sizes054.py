import tempfile,unittest
from pathlib import Path
from agent import Workspace
from project_sizes054 import run,request
class Sizes(unittest.TestCase):
 def test_metadata(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/"a.py").write_bytes(b"xx");(p/"mesh.glb").write_bytes(b"0"*5000);(p/"texture.png").write_bytes(b"0"*2000)
   (p/"secret.glb").write_bytes(b"0"*10000);(p/"ignore.zip").write_bytes(b"0"*10000)
   r=run(Workspace(p));self.assertIn("3 plików, razem 7002 B",r);self.assertLess(r.index("mesh.glb"),r.index("texture.png"))
   self.assertNotIn("secret",r);self.assertNotIn("ignore.zip",r);self.assertIn("nie zużycie RAM ani VRAM",r)
 def test_limit(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)
   for i in range(110):(p/f"a{i}.py").touch()
   r=run(Workspace(p));self.assertIn("100 plików",r);self.assertIn("Wynik ograniczony",r)
  self.assertTrue(request("Które pliki w projekcie są największe?"));self.assertFalse(request("Usuń największe pliki"))
