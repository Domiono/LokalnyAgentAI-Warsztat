import base64,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,part_edit067 as p
from part_edit_fixture067 import *
class NoModel:
 def complete(self,*arg):raise AssertionError
class PartEdit(unittest.TestCase):
 def test_actual_state(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
   try:
    with patch.object(s.chat,"stage",side_effect=AssertionError("remote not requested")):
     def send(q):return s.action("chat_send",{"text":q})
     def archive(q):return base64.b64decode(send(q)["model_archive"])
     base=archive(BASE);height=archive(HEIGHT);verify(base,height,"height");move=archive(MOVE);verify(height,move,"move")
     held=send(BAD);self.assertEqual(held["answer"],p.BAD);self.assertNotIn("model_archive",held)
     base=archive(SECOND);after=archive(SECOND_EDIT);verify(base,after,"second")
     send("Ile to 2+2?");held=send(STALE);self.assertEqual(held["answer"],p.BAD);self.assertNotIn("model_archive",held)
     archive(BRIDGE);held=send(BRIDGE_BAD);self.assertEqual(held["answer"],p.BAD);self.assertNotIn("model_archive",held)
   finally:mem.db.close()
 def test_revision_and_original(self):
  import natural_composition066 as n
  r,_,_,_=n.build(n.request(BASE));before=__import__("copy").deepcopy(r)
  h,moved=p.revise(r,p.request(HEIGHT));self.assertEqual(r,before);self.assertEqual(moved,["ozdoba","polka"])
  with self.assertRaises(ValueError):p.revise(r,p.request(BAD))
  self.assertIsNone(p.request("Zmien wysokosc szkicu 3d na 45 cm"))
