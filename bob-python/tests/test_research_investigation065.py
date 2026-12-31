import unittest,tempfile
from unittest.mock import patch
import research_investigation065 as a
from research_investigation_fixture065 import *
import web_search
class TestInvestigation(unittest.TestCase):
 def test_multiple_facets_reuse_missing(self):
  with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
   answer,anchor=a.run(a.request(Q))
   self.assertIn(EXPECTED,answer);self.assertEqual(anchor["sources"],URLS)
   self.assertEqual(len(anchor["read_sources"][0]["excerpts"]),2)
   self.assertEqual(answer.count("[S1]"),2);self.assertNotIn("SECRET_SNIPPET",answer)
   self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
 def test_privacy(self):
  for q in (BAD,"Zbadaj w internecie C:/path: cienie; teren","Zbadaj w internecie Silnik Alfa: mój projekt; cienie","Zbadaj w internecie Silnik Alfa: teren; teren","Zbadaj w internecie Silnik Alfa: Silnik Alfa; cienie"):
   self.assertEqual(a.request(q),())
  self.assertIsNone(a.request("Czy znasz Silnik Alfa?"))
  with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")):self.assertIn("Nie wysyłam prywatnego kontekstu",a.run(a.request(BAD))[0])
 def test_no_answer(self):
  with patch.object(web_search,"search",return_value={"links":[]}):
   answer,anchor=a.run(a.request(Q));self.assertIn("0/3",answer);self.assertIsNone(anchor)
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS)
   mem.db.close()
