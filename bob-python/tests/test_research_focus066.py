import unittest,tempfile
from unittest.mock import patch
from research_focus_fixture066 import *
import research_focus066,research_recovery065,web_search
class Focus066(unittest.TestCase):
 def test_state_retry_and_no_repeat(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(web_search,"general_html",side_effect=general) as g,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],SELECTED)
    self.assertIn(BODY[1],result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"]);self.assertEqual(s.call_count,1);self.assertEqual(g.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   mem.db.close()
 def test_failure_retains_original(self):
  with patch.object(web_search,"search",side_effect=search),patch.object(web_search,"general_html",side_effect=ValueError("blocked")) as g,patch.object(public_web,"read_url",side_effect=read):
   answer,links,_=research_recovery065.run(Q,QUERY)
   self.assertIn("Nie uzyskałem mocniejszego odczytu",answer);self.assertEqual(links,URLS[:1]);self.assertEqual(g.call_count,1)
 def test_no_retry_full_scope_negation_numbers(self):
  weak={"excerpts":[BODY[0]],"citation_indexes":[0]}
  self.assertEqual(research_focus066.plan(QUERY,[weak]),FOCUSED)
  for q in (QUERY+" bez soli",QUERY+" 2027","site:example.com "+QUERY):
   self.assertIsNone(research_focus066.plan(q,[weak]))
  self.assertIsNone(research_focus066.plan(QUERY,[{"excerpts":[BODY[1]],"citation_indexes":[0]}]))
  with patch.object(web_search,"search",return_value=response(QUERY,SELECTED)),patch.object(web_search,"general_html") as g,patch.object(public_web,"read_url",side_effect=read):
   self.assertEqual(research_recovery065.run(Q,QUERY)[1],SELECTED);g.assert_not_called()
