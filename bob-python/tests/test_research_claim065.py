import unittest,tempfile
from unittest.mock import patch
from research_claim_fixture065 import *
import web_search,research_claim065 as a
class Claim(unittest.TestCase):
 def test_conflict_retry(self):
  with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
   answer,anchor=a.run(a.request(Q));self.assertIn(EXPECTED,answer);self.assertEqual(anchor["sources"],URLS)
   self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
 def test_qualifiers(self):
  spec=a.request(Q);self.assertEqual(a.classify(BODIES[0],*spec),"yes");self.assertEqual(a.classify(BODIES[1],*spec),"no")
  for v in ("Może "+BODIES[0],BODIES[0]+" Ale tylko czasami.",BODIES[0].replace(".","?"),BODIES[0].replace("."," tylko w wersji testowej.")):
   self.assertIsNone(a.classify(v,*spec))
  self.assertEqual(a.request(BAD),())
  self.assertEqual(a.request(Q.replace("obsluguje","moze obslugiwac")),())
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS)
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")):
    self.assertIn("Nie wysyłam prywatnego",state.action("chat_send",{"text":BAD})["answer"])
   mem.db.close()
