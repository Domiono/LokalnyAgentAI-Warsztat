import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_three_fixture069 as f
class Three(unittest.TestCase):
 def test_plan_scope_and_budget(self):
  import research_matrix066 as m
  for q in (f.Q,"Porownaj w internecie Silnik Alfa, Silnik Beta i Silnik Gamma pod katem licencji","Czym roznia sie Silnik Alfa i Silnik Beta i Silnik Gamma pod wzgledem licencji?"):
   p=m.request(q);self.assertEqual(p,(m.THREE,"Silnik Alfa","Silnik Beta","Silnik Gamma","licencji"),q)
  for q in ("Porownaj Silnik Alfa, moj projekt i Silnik Gamma pod katem licencji","Porownaj Silnik Alfa, Silnik Beta, Silnik Gamma oraz Silnik Delta pod katem licencji","Porownaj Silnik Alfa, Silnik Beta i Silnik Gamma pod katem licencji oraz ceny","Czym roznia sie Silnik Alfa i Silnik Beta i Silnik Gamma?","Porownaj Silnik Alfa, Silnik Alfa i Silnik Gamma pod katem licencji"):
   self.assertEqual(m.request(q),(),q)
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=f.read) as r:
    result=state.action("chat_send",{"text":f.Q});self.assertIn(f.EXPECTED,result["answer"]);self.assertIn("Silnik Gamma: brak pasującego odczytu",result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    self.assertEqual(result["history"][-1]["sources"],f.URLS[:1])
    result=state.action("chat_send",{"text":f.FOLLOW});self.assertIn(f.NEXT,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[f.URLS[0]]+f.URLS[2:])
    self.assertEqual([x.args[0] for x in s.call_args_list],f.QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],f.URLS)
   mem.db.close()
if __name__=="__main__":unittest.main()
