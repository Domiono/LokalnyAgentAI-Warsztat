import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_phone_ready062 as ready
from godot_phone_ready_fixture062 import FILES,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class Test(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   try:
    answer=s.action("chat_send",{"text":"Czy projekt Godot jest gotowy na telefon?"})["answer"]
    for part in EXPECTED:self.assertIn(part,answer)
    self.assertNotIn("SYNTHETIC_IGNORED_FIELD",answer);self.assertNotIn("unused_missing",answer)
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
 def test_partial(self):
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   with self.assertRaises((ValueError,OSError)):ready.run(w)
   (Path(td)/"project.godot").write_bytes(FILES["project.godot"])
   self.assertIn("deklaracje niepotwierdzone",ready.run(w))
