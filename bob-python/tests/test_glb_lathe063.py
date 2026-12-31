import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_lathe063 as lathe
from glb_lathe_fixture063 import Q,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Lathe(unittest.TestCase):
 def test_shape(self):
  raw,p,r=lathe.build(lathe.request(Q));verify(raw)
  for q in (BAD,"Utworz bryle obrotowa: 0/0; 10/3 cm","Utworz bryle obrotowa: 0/2; 0/3 cm"):
   with self.assertRaises(ValueError):lathe.build(lathe.request(q))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    res=s.action("chat_send",{"text":Q});self.assertIn("256 trójkątów",res["answer"])
    self.assertTrue(res.get("model_archive"))
    verify(base64.b64decode(res["model_archive"]))
    bad=s.action("chat_send",{"text":BAD});self.assertIn("Nie utworzyłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
   finally:m.db.close()
