import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_wall_open065 as wall
from glb_wall_open_fixture065 import Q,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Wall(unittest.TestCase):
 def test_shape(self):
  raw,p,r=wall.build(wall.request(Q));verify(raw)
  for q in (BAD,Q.replace("40/0","0/0"),Q.replace("200/100/120/100","200/100/400/100"),Q.replace("420x280x20","420x280x0")):
   with self.assertRaises(ValueError):wall.build(wall.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("120 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"));verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
   finally:m.db.close()
