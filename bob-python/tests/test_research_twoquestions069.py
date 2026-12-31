import unittest,tempfile
from unittest.mock import patch
from research_twoquestions_fixture069 import *
import web_search
class TwoQuestions(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"])
    a=state.chat.last_anchor();self.assertEqual(a["sources"],URLS[:2]);self.assertEqual([x["sources"][0]["source"] for x in a["research_questions069"]],[1,2])
    result=state.action("chat_send",{"text":Q2});self.assertIn(EXPECTED,result["answer"]);self.assertIn(REUSE,result["answer"])
    a=state.chat.last_anchor();self.assertEqual(a["sources"],[URLS[2]]);self.assertEqual(a["read_sources"][0]["citation_indexes"],[0,1])
    result=state.action("chat_send",{"text":Q3});self.assertIn(PARTIAL,result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    a=state.chat.last_anchor();self.assertEqual(a["sources"],[URLS[3]]);self.assertEqual(a["research_questions069"][1]["sources"],[])
    self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   mem.db.close()
 def test_privacy_and_decomposition_guards(self):
  import research_twoquestions069 as r
  self.assertEqual([q for _,q in r.request(Q)],QUERIES[:2])
  self.assertIsNone(r.request("Co to jest fotosynteza i grawitacja?"))
  self.assertIsNone(r.request("Zmieńmy temat, co to jest fotosynteza?"))
  self.assertIsNone(r.request("Chcę się dowiedzieć, co to jest fotosynteza?"))
  self.assertIsNone(r.request('Co to jest "warm cache i czym jest cold cache"?'))
  for text in ["Co to jest fotosynteza i gdzie mieszka Jan Kowalski?","Co to jest fotosynteza i jaka jest jego masa?","Co to jest fotosynteza i czym jest grawitacja i czym jest ciśnienie?","Co to jest fotosynteza i czym jest mój token?"]:
   self.assertEqual(r.request(text),(),text)
  with patch.object(web_search,"search",side_effect=AssertionError("network")):
   self.assertIn("Nie wysłałem",r.run(())[0])
 def test_provider_outage_no_automatic_repeat(self):
  import research_twoquestions069 as r
  with patch.object(web_search,"search",side_effect=OSError("Synthetic provider offline")) as s,patch.object(public_web,"read_url",side_effect=AssertionError("network")):
   answer,a=r.run(r.request(Q))
   self.assertIn("Nie ponawiam automatycznie połączenia",answer);self.assertEqual(s.call_count,1);self.assertIsNone(a)
