import tempfile,unittest
from pathlib import Path
from agent import Workspace
from todo_audit054 import request,run,markers
class TestTodo(unittest.TestCase):
 def test_inventory(self):
  self.assertTrue(request("Pokaż TODO i FIXME w projekcie"))
  self.assertFalse(request("Napisz bajkę o TODO"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)
   files={"a.py":'# TODO: no raw secret\nx="# FIXME: decoy"\n"""\n# TODO: triple decoy\n"""\nx=1 # FIXME: private detail\n# not TODO\n',"b.gd":"## todo: private detail\nvar msg = '# TODO: hidden'\n","secret.py":"# TODO private file\n","ignore.txt":"# TODO unrelated\n"}
   for k,v in files.items():(p/k).write_text(v)
   r=run(Workspace(p))
   for x in ("TODO 2, FIXME 1","TODO — a.py:1","FIXME — a.py:6","TODO — b.gd:1","Sprawdzono 2"):self.assertIn(x,r)
   for x in ("raw secret","private detail","decoy","secret.py","ignore.txt","a.py:4"):self.assertNotIn(x,r)
   self.assertEqual(files,{k:(p/k).read_text() for k in files})
 def test_partial(self):
  self.assertEqual(markers('# TODO: first\ns=f"{x}"\n# FIXME: unknown\n'),([(1,"TODO")],True))
  self.assertEqual(markers('"""\n# TODO: fake\n'),([],True))
 def test_cap(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/"a.py").write_text("# TODO\n"*20)
   r=run(Workspace(p));self.assertIn("TODO 20",r);self.assertEqual(r.count("• TODO"),15);self.assertIn("Wynik ograniczony",r)
