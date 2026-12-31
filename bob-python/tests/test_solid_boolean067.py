import base64,tempfile,unittest
from agent import Workspace,Memory
import gui,solid_boolean067 as s
from solid_boolean_fixture067 import *
class NoModel:
 def complete(self,*arg):raise AssertionError
class SolidBoolean(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   try:
    for i,q in enumerate((Q,Q2),1):
     res=state.action("chat_send",{"text":q});verify(base64.b64decode(res["model_archive"]),i)
    for q in (BAD,BAD2,BAD3):
     res=state.action("chat_send",{"text":q});self.assertEqual(res["answer"],s.BAD);self.assertNotIn("model_archive",res)
   finally:mem.db.close()
 def test_csg_no_silent_details(self):
  self.assertEqual(s.request(Q+" Jeszcze zaokrąglij."),())
  self.assertIsNone(s.request("Zrob bryle 3D 80x60x30 cm"))
