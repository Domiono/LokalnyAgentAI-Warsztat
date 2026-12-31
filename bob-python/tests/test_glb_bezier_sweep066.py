import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_bezier_sweep066 as s
from glb_bezier_sweep_fixture066 import Q,BAD,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Sweep(unittest.TestCase):
 def test_geometry(self):
  raw,p,r=s.build(s.request(Q));verify(raw)
  for q in (BAD,Q.replace("5 cm","45 cm"),Q.replace("100/100/50","50/100/0")):
   with self.assertRaises(ValueError):s.build(s.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   try:
    res=state.action("chat_send",{"text":Q});self.assertIn("1056 trójkątów",res["answer"]);verify(base64.b64decode(res["model_archive"]))
    bad=state.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem zakrzywionej bryły",bad["answer"]);self.assertNotIn("model_archive",bad)
   finally:mem.db.close()
