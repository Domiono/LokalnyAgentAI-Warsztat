import unittest,tempfile,copy
from unittest.mock import patch
import research_device_fit064 as d,research_pair062,web_search,public_web
from research_pair_ram_fixture063 import Q,URLS,search,read
ASK="Mam 5 GB wolnego RAM, czy wystarczy?"
class TestDeviceFit(unittest.TestCase):
 def setUp(self):
  with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):_,self.a=research_pair062.run(research_pair062.request(Q))
 def test_actual_units_and_context(self):
  out=d.answer(self.a,d.request(ASK))
  self.assertIn("Silnik Alfa: zapas 0.93 GiB",out);self.assertIn("Silnik Beta: brakuje 2.79 GiB",out)
  self.assertIn("[S1]",out);self.assertIn("[S2]",out);self.assertIn("nie test uruchomienia",out)
  a=copy.deepcopy(self.a);a["read_sources"][1]["excerpts"][0]=a["read_sources"][1]["excerpts"][0].replace("8 GB","8 GiB")
  self.assertIn("brakuje 3.34 GiB",d.answer(a,d.request(ASK)))
 def test_single_and_conflict(self):
  a={"kind":"research","adaptive_criterion064":"requirements","research_topic061":"Silnik Alfa","sources":[URLS[0]],"read_sources":[self.a["read_sources"][0]]}
  self.assertIn("Silnik Alfa: zapas",d.answer(a,d.request(ASK)))
  a["sources"].append("https://example.net/a");r=copy.deepcopy(a["read_sources"][0]);r["url"]=a["sources"][1];r["excerpts"][0]=r["excerpts"][0].replace("4 GB","6 GB");a["read_sources"].append(r)
  self.assertIn("sprzeczne wymagania",d.answer(a,d.request(ASK)))
  a["read_sources"][0]["excerpts"][0]=a["read_sources"][0]["excerpts"][0].replace("minimum RAM","minimum VRAM")
  self.assertIn("brakuje",d.answer(a,d.request(ASK)))
 def test_live_and_hold(self):
  q=d.request("Czy mój RAM wystarczy?")
  self.assertIn("Odczyt systemu: 8.00 GiB",d.answer(self.a,q,8589934592))
  self.assertIn("Nie odczytałem",d.answer(self.a,q,None))
  self.assertEqual(d.answer(None,d.request(ASK)),d.HOLD)
  self.assertIsNone(d.request("Mam 5 GB RAM jaki model wybrać"))
 def test_chat_no_external(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as p:
   mem=Memory(":memory:");s=gui.State(Workspace(p),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
    s.action("chat_send",{"text":Q})
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")),patch.object(public_web,"read_url",side_effect=AssertionError("unexpected read")):
    res=s.action("chat_send",{"text":ASK});self.assertIn("Silnik Beta: brakuje",res["answer"]);self.assertEqual(res["history"][-1]["sources"],URLS)
    with patch("model_profiles.available_windows_ram",return_value=8589934592):
     res=s.action("chat_send",{"text":"Czy mój RAM wystarczy?"});self.assertIn("Odczyt systemu: 8.00 GiB",res["answer"])
   mem.db.close()
