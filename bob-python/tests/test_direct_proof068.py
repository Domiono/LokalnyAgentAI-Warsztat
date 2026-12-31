import tempfile,unittest,copy
from unittest.mock import patch
import gui,web_search,public_web,direct_proof068 as p
from agent import Workspace,Memory
from direct_proof_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class DirectProof068(unittest.TestCase):
 def test_state_missing_retry_partial_and_alias(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());reads,read=fixture()
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected broad search")) as get,patch.object(public_web,"read_url",side_effect=read):
    r=s.action("chat_send",{"text":Q});a=s.chat.last_anchor();self.assertIn(INCOMPLETE,r["answer"]);self.assertEqual(a["sources"],[URLS[1]]);self.assertEqual([x["state"] for x in a[p.KEY]],["failed","full"])
    old=a["read_sources"][0]
    h=s.action("chat_send",{"text":"Szukaj dalej"});self.assertIn("Podaj dwa nowe adresy",h["answer"]);self.assertEqual(reads,URLS[:2])
    r=s.action("chat_send",{"text":RETRY});a=s.chat.last_anchor();self.assertIn(SHARED,r["answer"]);self.assertEqual(a["sources"],[URLS[1],URLS[0]]);self.assertEqual(a["read_sources"][0],old);self.assertEqual(a["source_synthesis068"]["state"],"shared")
    r=s.action("chat_send",{"text":RETRY});self.assertIn(p.HOLD,r["answer"]);self.assertEqual(reads,URLS[:2]+URLS[:1])
    r=s.action("chat_send",{"text":Q2});a=s.chat.last_anchor();self.assertIn(INCOMPLETE,r["answer"]);self.assertEqual([x["state"] for x in a[p.KEY]],["full","partial"]);self.assertNotIn("9 kg:",r["answer"])
    r=s.action("chat_send",{"text":Q3});a=s.chat.last_anchor();self.assertEqual([x["state"] for x in a[p.KEY]],["full","duplicate"]);self.assertEqual(a["sources"],URLS[5:]);self.assertIn("Nie liczę go jako drugiego źródła",r["answer"])
    self.assertEqual(reads,URLS[:2]+URLS[:1]+URLS[2:5]);get.assert_not_called()
   mem.db.close()
 def test_bad_mapping_no_retry(self):
  reads,read=fixture()
  with patch.object(public_web,"read_url",side_effect=read):
   _,a=p.run(*URLS[:2],QUERY)
   bad=copy.deepcopy(a);bad[p.KEY][0]["requested"]=URLS[2];self.assertIsNone(p.missing(bad))
   before=list(reads);self.assertIn(p.HOLD,p.retry(bad)[0]);self.assertEqual(reads,before)
