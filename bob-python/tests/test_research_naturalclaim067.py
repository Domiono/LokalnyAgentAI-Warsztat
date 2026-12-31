import tempfile,unittest
from unittest.mock import patch
from research_naturalclaim_fixture067 import *
import web_search,research_claim_natural067 as n,research
class NaturalClaim067(unittest.TestCase):
 def test_state_natural_direct_over_first_weak(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  self.assertIsNone(research.query(Q));self.assertIsNotNone(n.request(Q))
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],SELECTED);self.assertIn(EXPECTED,one["answer"]);self.assertIn(BODY[3],one["answer"]);self.assertNotIn("UNVERIFIED",one["answer"]);self.assertEqual([x.args[0] for x in get.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_guards(self):
  for q in ["Czy moje konto obsługuje format XYZ?","Czy ten program obsługuje format XYZ?","Czy Silnik Gamma obsługuje format XYZ lub ABC?","Czy Adam oferuje wynajem auta?","Czy mogę napisać bajkę?","Czy program Gamma działa?","Czy Silnik Gamma nie obsługuje format XYZ?"]:
   self.assertIsNone(n.request(q),q)
  self.assertEqual(n.request(Q_ASCII)[1],n.request(Q)[1])
