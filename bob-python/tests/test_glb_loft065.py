import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_loft065 as loft
from glb_loft_fixture065 import Q,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Loft(unittest.TestCase):
 def test_shape(self):
  raw,p,r=loft.build(loft.request(Q));verify(raw)
  for q in (BAD,Q.replace("20x20","20x30"),Q.replace("srodek 15/0","srodek 400/0"),Q.replace("100 cm","500 cm")):
   with self.assertRaises(ValueError):loft.build(loft.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("96 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"));verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
   finally:m.db.close()
