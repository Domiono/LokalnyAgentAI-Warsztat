import unittest,tempfile
from unittest.mock import patch
import research_adaptive064 as a
from research_adaptive_fixture064 import Q,BAD,QUERIES,READS,URLS,EXPECTED,search,read
import web_search,public_web
class TestAdaptive(unittest.TestCase):
 def test_plan_and_retry(self):
  with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
   answer,anchor=a.run(a.request(Q))
   self.assertIn(EXPECTED,answer);self.assertIn("Liczba prób wyszukiwania: 2",answer)
   self.assertNotIn("9999",answer);self.assertNotIn("imaginary program",answer)
   self.assertEqual(anchor["sources"],URLS);self.assertEqual(anchor["research_topic061"],"Silnik Alfa")
   self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
 def test_early_stop_and_missing(self):
  found={"provider":"Synthetic QA","links":[{"url":u,"label":"test","snippet":""} for u in URLS]}
  with patch.object(web_search,"search",return_value=found) as s,patch.object(public_web,"read_url",side_effect=read):
   answer,anchor=a.run(a.request(Q));self.assertIn(EXPECTED,answer);self.assertEqual(s.call_count,1)
  with patch.object(web_search,"search",return_value={"links":[]}) as s:
   answer,anchor=a.run(a.request(Q));self.assertIn("Nie potwierdziłem fragmentu",answer);self.assertEqual(s.call_count,2);self.assertEqual(anchor["sources"],[])
 def test_privacy_and_other_routes(self):
  for q in (BAD,"Ile kosztuje mój projekt?","Ile kosztuje Bob?","Ile kosztuje C:/secret?"):
   self.assertEqual(a.request(q),())
  for q in ("Ile kosztuje doba wynajmu, jaka kaucja?","Napisz bajkę","a ile to kosztuje?"):self.assertIsNone(a.request(q))
  self.assertEqual(a.request("Jaka jest licencja Silnik Alfa?"),("Silnik Alfa","license"))
  self.assertEqual(a.request("Jakie wymagania ma Silnik Alfa?"),("Silnik Alfa","requirements"))
  with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")):self.assertIn("Nie wysyłam prywatnego kontekstu",a.run(a.request(BAD))[0])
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
