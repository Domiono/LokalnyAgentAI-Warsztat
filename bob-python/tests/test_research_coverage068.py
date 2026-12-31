import tempfile,unittest,copy
from unittest.mock import patch
import gui,web_search,public_web,research_synthesis068 as synthesis
from agent import Workspace,Memory
from research_coverage_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Coverage068(unittest.TestCase):
 def test_state_context_distributed_missing(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});a=s.chat.last_anchor()
    self.assertEqual(a[synthesis.KEY]["state"],"contextual");self.assertIn(CONTEXT,one["answer"]);self.assertIn(BODY[0],one["answer"]);self.assertEqual(a["goal_public068"]["last_step"]["status"],"inconclusive")
    self.assertEqual([x["source"] for x in a[synthesis.KEY]["coverage"]["contextual_sources"]],[1])
    tampered=copy.deepcopy(a);tampered["read_sources"][0]["section_context066"]["body_index"]=31
    self.assertEqual(synthesis.assess(tampered,QUERY)[0]["state"],"unknown")
    two=s.action("chat_send",{"text":Q2});self.assertIn(DISTRIBUTED,two["answer"]);a=s.chat.last_anchor();self.assertEqual(a[synthesis.KEY]["state"],"unknown");self.assertEqual(a[synthesis.KEY]["coverage"]["missing_body_terms"],[])
    three=s.action("chat_send",{"text":Q3});self.assertIn(MISSING,three["answer"]);self.assertNotIn("UNVERIFIED",three["answer"])
    self.assertEqual([x.args[0] for x in get.call_args_list],[QUERY,QUERY2,QUERY3]);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
