import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import gui,startup_triage064 as a
from agent import Workspace,Memory
from startup_triage_fixture064 import FILES,Q,FOLLOW,ADDED,PYQ,PYFILES
class NoModel:
 def complete(self,*args):raise AssertionError
class Triage(unittest.TestCase):
 def test_routes(self):
  self.assertEqual(a.request(Q,None),"start");self.assertIsNone(a.request(FOLLOW,None));self.assertIsNone(a.request("Napisz bajke o grze ktora nie startuje",None))
  self.assertEqual(a.request(FOLLOW,{"kind":"project_read","scope":"startup_triage064"}),"follow")
 def test_godot(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d)
   for n,b in FILES.items():(r/n).write_bytes(b)
   w=Workspace(d);out=a.run(w,"start");self.assertIn("Rozpoznałem Godot",out);self.assertIn("startową: missing.tres",out);self.assertNotIn("unused_missing",out)
   for n,b in ADDED.items():(r/n).write_bytes(b)
   out=a.run(w,"follow");self.assertIn("startową: missing_base.gd",out);self.assertNotIn("startową: missing.tres",out)
 def test_python_and_ambiguity(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d)
   for n,b in PYFILES.items():(r/n).write_bytes(b)
   w=Workspace(d);self.assertIn("zależności: yaml",a.run(w,"start"))
   (r/"main.py").write_text("print(1\n");self.assertIn("main.py, wiersz 1",a.run(w,"start"))
   (r/"app.py").write_text("pass\n");self.assertIn(a.HOLD,a.run(w,"start"))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d)
   for n,b in FILES.items():(r/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    with patch("web_search.search",side_effect=AssertionError):
     self.assertIn("startową: missing.tres",s.action("chat_send",{"text":Q})["answer"])
     for n,b in ADDED.items():(r/n).write_bytes(b)
     self.assertIn("startową: missing_base.gd",s.action("chat_send",{"text":FOLLOW})["answer"])
   finally:mem.db.close()
