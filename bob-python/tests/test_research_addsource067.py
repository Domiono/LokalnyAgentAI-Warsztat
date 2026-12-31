import tempfile,unittest
from unittest.mock import patch
from research_addsource_fixture067 import *
import web_search,research_addsource067 as r
class AddSource067(unittest.TestCase):
 def test_state_new_source_comparison_preserves_prior(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],URLS[:1])
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,two["answer"]);self.assertIn("Źródła różnią się podaną wartością",two["answer"]);self.assertIn(BODY[1],two["answer"]);self.assertEqual(two["history"][-1]["sources"],URLS)
    three=s.action("chat_send",{"text":FOLLOW});self.assertIn("Ten adres już jest",three["answer"]);self.assertEqual(get.call_count,1);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_bad_url_and_no_prior_evidence(self):
  self.assertEqual(r.request("Porównaj poprzednie źródła z https://example.com/konto"),())
  self.assertIsNone(r.request("Porównaj źródła https://example.com/a i https://example.com/b pod kątem testu"))
  with patch.object(public_web,"read_url") as read:
   answer,a=r.run(None,r.request(FOLLOW));self.assertEqual(answer,r.HOLD);self.assertIsNone(a);read.assert_not_called()
