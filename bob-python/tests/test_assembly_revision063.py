import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,assembly_revision063 as m
from assembly_revision_fixture063 import FILES,Q,REV,REV2,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Revision(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(m.request(REV),("o",(100,50,-100)))
  self.assertEqual(m.request(REV2),("na",(150,0,100)))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    def send(q):return s.action("chat_send",{"text":q})
    self.assertIn("Nie zmieniłem",send(REV)["answer"])
    a=send(Q);b=send(REV);c=send(REV2)
    self.assertIn("Zmieniłem tylko położenie",b["answer"]);self.assertIn("Zmieniłem tylko położenie",c["answer"])
    verify(*(base64.b64decode(r["model_archive"]) for r in (a,b,c)))
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
    (d/"B.glb").write_bytes(FILES["A.glb"])
    held=send(REV);self.assertIn("Nie zmieniłem",held["answer"]);self.assertFalse(held.get("model_archive"))
   finally:memory.db.close()
