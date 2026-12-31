import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
from python_startup062 import run,request
from python_startup_fixture062 import FILES,EXPECTED
class Startup(unittest.TestCase):
 def test_closure(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for p,b in FILES.items():(d/p).write_bytes(b)
   a=run(SimpleNamespace(root=d),"main.py")
   for s in EXPECTED:self.assertIn(s,a)
   self.assertNotIn("unrelated",a);self.assertEqual(FILES,{p:(d/p).read_bytes() for p in FILES})
 def test_guard(self):
  self.assertEqual(request("Sprawdź, czego brakuje do uruchomienia main.py"),"main.py")
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   with self.assertRaises((ValueError,OSError)):run(SimpleNamespace(root=d),"../a.py")
