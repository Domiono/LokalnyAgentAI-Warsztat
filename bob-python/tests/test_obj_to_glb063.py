import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,obj_to_glb063 as convert
from obj_to_glb_fixture063 import FILES,Q,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Obj(unittest.TestCase):
 def test_shape(self):
  raw,p,r=convert.build(FILES["Model.obj"].decode());verify(raw)
  for text in (FILES["Bad.obj"].decode(),"v 0 0 0\nv 2 0 0\nv 0 1 0\nf 1 2 8\n","v 0 0 0\nv 1 0 0\nv 1 1 0\nv 0 1 1\nf 1 2 3 4"):
   with self.assertRaises(ValueError):convert.build(text)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("2 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"));verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie przekonwertowałem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
