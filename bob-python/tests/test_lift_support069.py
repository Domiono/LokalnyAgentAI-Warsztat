import base64,tempfile,unittest,os
from unittest.mock import patch
from agent import Workspace,Memory
import gui,lift_support069 as l
from lift_support_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class LiftSupport(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   def create(q):return base64.b64decode(send(q)["model_archive"])
   def edit(q,old,case):
    previous=s.chat.last_anchor();result=send(q);self.assertIn("Ustawiłem górę części",result["answer"]);new=base64.b64decode(result["model_archive"]);p=verify(old,new,case);anchor=s.chat.last_anchor()
    self.assertEqual(p["artifact_sha256"],anchor["lift_support069"]["artifact_sha256"]);self.assertEqual(p["supports"],anchor["lift_support069"]["supports"]);self.assertEqual(p["moved"],anchor["lift_support069"]["moved"]);self.assertFalse(anchor["lift_support069"]["model_invoked"])
    from local_blender059 import revision
    self.assertEqual(anchor["previous_sketch"],revision(previous));return new
   try:
    original=create(TABLE);edit(RAISE,original,"raise")
    original=create(STAND);lower=edit(LOWER,original,"lower");again=edit(AGAIN,lower,"again")
    self.assertEqual(contents(original)[0],contents(again)[0]) # back to same exact geometry within numeric precision tested below
   finally:mem.db.close()
 def test_holds(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   def send(q):return s.action("chat_send",{"text":q})
   try:
    for source,q in ((TABLE,BAD),(STAND,BADFLOOR),(SHARED,BADSHARED)):
     self.assertIn("model_archive",send(source));r=send(q);self.assertEqual(r["answer"],l.BAD);self.assertNotIn("model_archive",r)
    send(TABLE);send("Oblicz 2+3");r=send(RAISE);self.assertEqual(r["answer"],l.BAD);self.assertNotIn("model_archive",r)
   finally:mem.db.close()
if __name__=="__main__":unittest.main()
