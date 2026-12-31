import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,natural_composition066 as n
from natural_composition_fixture066 import Q,Q2,BAD,AMBIG,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Prose(unittest.TestCase):
 def test_geometry(self):
  for i,q in enumerate((Q,Q2),1):
   r,p,a,report=n.build(n.request(q));verify(a,i)
  with self.assertRaises(ValueError):n.build(n.request(BAD))
  self.assertFalse(n.request(AMBIG));self.assertFalse(n.request(Q2.replace("glebokosci 40 cm i ","")))
  self.assertFalse(n.request(Q2+" Na nich postaw zielona plyte 5 na 5 na 5 cm."))
  self.assertIsNone(n.request("Zrob model 3D krzesla"))
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
   try:
    for i,q in enumerate((Q,Q2),1):
     res=s.action("chat_send",{"text":q});self.assertIn("Zbudowałem model z opisu",res["answer"]);verify(base64.b64decode(res["model_archive"]),i)
     self.assertEqual(res["history"][-2]["content"],q)
    for cmd in (BAD,AMBIG):
     bad=s.action("chat_send",{"text":cmd});self.assertIn("Nie utworzyłem modelu z opisu",bad["answer"]);self.assertNotIn("model_archive",bad)
   finally:mem.db.close()
