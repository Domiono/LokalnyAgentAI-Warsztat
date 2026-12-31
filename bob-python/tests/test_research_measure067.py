import tempfile,unittest
from unittest.mock import patch
from research_measure_fixture067 import *
import web_search,research_measure067 as m
class Measure067(unittest.TestCase):
 def test_state_matrix_then_exact_difference(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],URLS)
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,two["answer"]);self.assertIn("Urządzenie Alfa: 7.5 kg [S1]",two["answer"]);self.assertIn("Urządzenie Beta: 4 kg [S2]",two["answer"]);self.assertEqual(get.call_count,2);self.assertEqual(rd.call_count,2)
   mem.db.close()
 def test_ambiguity_units_and_metadata(self):
  cells=[{"topic":"Urządzenie Alfa","criterion":"masy","source":1},{"topic":"Urządzenie Beta","criterion":"masy","source":2}]
  rows=[{"kind":"web","url":url,"excerpts":[v],"citation_indexes":[0]} for url,v in zip(URLS,BODY)]
  a={"natural_matrix066":cells,"sources":URLS,"read_sources":rows}
  self.assertIn(EXPECTED,m.answer(a,"masa"))
  rows[1]["excerpts"]=["Urządzenie Beta: masa wynosi 4000 g."]
  self.assertIn(EXPECTED,m.answer(a,"masa"));self.assertIn("4000 g = 4 kg",m.answer(a,"masa"))
  for quote in ("Urządzenie Beta: masa wynosi około 4 kg.","Urządzenie Beta: masa wynosi od 3 do 4 kg.","Urządzenie Beta i Urządzenie Alfa: masa wynosi 4 kg.","Urządzenie Beta: masa wynosi 4 W.","Urządzenie Beta: masa wynosi 4 kg/m."):
   rows[1]["excerpts"]=[quote];self.assertEqual(m.answer(a,"masa"),m.HOLD,quote)
  self.assertIsNotNone(m.extract("Model X: długość wynosi 20 cm.","dlugosc"))
  self.assertIsNotNone(m.extract("Model X: moc wynosi 3 kW.","moc"))
