import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_units_fixture069 as f
class Units(unittest.TestCase):
 def test_exact_factors_and_fail_closed(self):
  from decimal import Decimal
  import research_measure067 as m,research_trace068 as trace
  for metric,value,unit,converted,base in (("masa","1.125","g","0.001125","kg"),("dlugosc","800","mm","0.8","m"),("wysokosc","25","cm","0.25","m"),("szerokosc","0.5","m","0.5","m"),("moc","500","w","0.5","kW"),("czas","1.5","min","90","s"),("czas","0.25","h","900","s")):
   actual,b=m.convert(Decimal(value),unit,metric);self.assertEqual(actual,Decimal(converted));self.assertEqual(b,base)
  for text,metric in (("Model Beta: masa wynosi 5 kg/m.","masa"),("Model Beta: masa wynosi −5 kg.","masa"),("Model Beta: długość wynosi 4 m/s.","dlugosc"),("Model Beta: moc wynosi 3 w sytuacji testowej.","moc"),("W sytuacji testowej model: moc wynosi 3 w przykładzie.","moc"),("Model Beta: moc wynosi 3 W/h.","moc"),("Model Beta: masa wynosi około 4 kg.","masa")):
   self.assertIsNone(m.extract(text,metric),text)
  self.assertEqual(trace._value("0.001125 kg"),("0.001125","kg"))
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=f.read) as r:
    result=state.action("chat_send",{"text":f.Q});self.assertEqual(result["history"][-1]["sources"],f.URLS)
    result=state.action("chat_send",{"text":f.FOLLOW});self.assertIn(f.EXPECTED,result["answer"]);self.assertIn(f.CONVERT,result["answer"])
    result=state.action("chat_send",{"text":f.TRACE});self.assertIn(f.TRACE_EXPECT,result["answer"]);self.assertTrue(all(v in result["answer"] for v in f.BODY))
    self.assertEqual(s.call_count,2);self.assertEqual([x.args[0] for x in r.call_args_list],f.URLS)
   mem.db.close()
if __name__=="__main__":unittest.main()
