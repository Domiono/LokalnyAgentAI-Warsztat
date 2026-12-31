import tempfile,unittest
from unittest.mock import patch
from research_bilingual_fixture067 import *
import web_search,research_bilingual067 as b,research_recovery065
class Bilingual067(unittest.TestCase):
 def test_state_bilingual_actual_strong_read(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(web_search,"general_html",side_effect=general) as second,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],SELECTED);self.assertIn(EXPECTED,one["answer"]);self.assertIn(BODY[1],one["answer"]);self.assertNotIn("UNVERIFIED",one["answer"]);self.assertEqual(get.call_count,1);self.assertEqual(second.call_count,1);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_plan_and_failure_bound(self):
  self.assertEqual(b.plan(QUERY)[0],FOCUSED);self.assertEqual(b.plan("GammaRT sledzenie promieni")[0],FOCUSED)
  for q in ["śledzenie promieni","moje konto śledzenie promieni","GammaRT bez śledzenia promieni","GammaRT sheet rendering","site:example.com śledzenie promieni"]:
   self.assertIsNone(b.plan(q),q)
  with patch.object(web_search,"search",side_effect=search),patch.object(web_search,"general_html",side_effect=ValueError("blocked")) as retry,patch.object(web_search,"specialized") as extra,patch.object(public_web,"read_url",side_effect=read):
   answer,links,_=research_recovery065.run(Q,QUERY);self.assertEqual(links,URLS[:1]);self.assertIn("Nie potwierdziłem mocniejszego odczytu",answer);self.assertEqual(retry.call_count,1);extra.assert_not_called()
