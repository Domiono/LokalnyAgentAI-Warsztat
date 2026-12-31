import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,profile_revision063 as m
from profile_revision_fixture063 import LATHE,POLYGON,REV,REV2,BAD,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Revision(unittest.TestCase):
 def test_policy(self):
  self.assertIsNone(m.request("Zmien wysokosc na 30 cm",None))
  self.assertEqual(m.request(REV,None),.8)
  for a in (None,{"kind":"local_chat_history","profile_solid063":"lathe","points":[[0,0],[1,1]]}):
   with self.assertRaises(ValueError):m.revise(a,.8)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    def chat(q):return s.action("chat_send",{"text":q})
    self.assertIn("Nie zmieniłem wysokości",chat(REV)["answer"])
    for q,r,mode in ((LATHE,REV,"lathe"),(POLYGON,REV2,"polygon")):
     before=chat(q);after=chat(r);self.assertIn("Zmieniłem tylko wysokość",after["answer"])
     verify(base64.b64decode(before["model_archive"]),base64.b64decode(after["model_archive"]),mode)
    bad=chat(BAD);self.assertIn("Nie zmieniłem",bad["answer"]);self.assertFalse(bad.get("model_archive"))
   finally:memory.db.close()
