import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_claim_diversity_fixture069 as f
class ClaimDiversity(unittest.TestCase):
 def test_redundant_publishers_prompt_bounded_second_read_and_failed_provider_holds(self):
  import research_claim065 as claim,research_claim_natural067
  spec=research_claim_natural067.request(f.Q)
  first=f.search(spec[0]);first["links"]=first["links"][:2]
  second=f.search(f.Q2)
  with patch.object(web_search,"search",side_effect=[first,second]) as search,patch.object(public_web,"read_url",side_effect=f.read) as rd:
   answer,a=claim.run(spec);self.assertIn(f.EXPECTED,answer);self.assertEqual(a["sources"],f.URLS);self.assertEqual(search.call_count,2);self.assertEqual([x.args[0] for x in rd.call_args_list],f.URLS)
  with patch.object(web_search,"search",side_effect=public_web.RateLimit("synthetic")) as search,patch.object(public_web,"read_url",side_effect=AssertionError):
   answer,a=claim.run(spec);self.assertIsNone(a);self.assertIn("Nie ponawiam automatycznie",answer);self.assertEqual(search.call_count,1)
  with patch.object(web_search,"search",side_effect=[first,public_web.RateLimit("synthetic")]) as search,patch.object(public_web,"read_url",side_effect=f.read) as rd:
   answer,a=claim.run(spec);self.assertEqual(a["sources"],f.URLS[:2]);self.assertNotIn(f.EXPECTED,answer);self.assertIn("Nie ponawiam automatycznie",answer);self.assertIn(f.SHARED,answer);self.assertEqual(search.call_count,2)
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=f.read) as r:
    result=state.action("chat_send",{"text":f.Q});self.assertIn(f.EXPECTED,result["answer"]);self.assertIn(f.SHARED,result["answer"])
    self.assertEqual(result["history"][-1]["sources"],f.URLS);self.assertIn(f.BODY[2],result["answer"]);self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],f.URLS)
   mem.db.close()
if __name__=="__main__":unittest.main()
