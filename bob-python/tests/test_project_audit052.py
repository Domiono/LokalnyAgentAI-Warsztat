import tempfile,unittest
from pathlib import Path
from agent import Workspace
from project_audit052 import command,run
class Audit(unittest.TestCase):
 def test_read_only(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)
   files={"a.py":b"def a():\r\n    return 1\r\n","b.py":b"def a():\r\n    return 1\r\n","c.py":b"def a():\n    return 1\n","broken.json":b'{"x":1} trailing',"tree.gd":b"extends RefCounted\n"}
   for k,v in files.items():(p/k).write_bytes(v)
   w=Workspace(td)
   a=run(w,command("Sprawdź składnię projektu"));self.assertIn("błędy: 1",a);self.assertIn("ograniczona kontrola GDScript bez wykrytej usterki: 1",a)
   a=run(w,command("Znajdź identyczne pliki projektu"));self.assertIn("Grupy identyczne: 1",a);self.assertIn("a.py = b.py",a);self.assertNotIn("c.py",a)
   a=run(w,command("Porównaj pliki a.py i c.py"));self.assertIn("Różne bajtowo",a);self.assertIn("wierszu 1",a)
   self.assertIn("Identyczne bajtowo",run(w,command("Porównaj pliki a.py i b.py")))
   self.assertEqual({k:(p/k).read_bytes() for k in files},files)
 def test_scope_and_caps(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)
   for i in range(43):(p/f"a{i}.py").write_text("return_invalid = 1")
   w=Workspace(td);self.assertIn("odczytano 40",run(w,("syntax",)));self.assertIn("Wynik ograniczony",run(w,("duplicates",)))
   with self.assertRaises(ValueError):run(w,("compare","../a.py","a1.py"))
   self.assertIsNone(command("Porównaj pliki a.py i a.py"))
   self.assertIsNone(command("Zmień pliki a.py i b.py"))
if __name__=="__main__":unittest.main()
