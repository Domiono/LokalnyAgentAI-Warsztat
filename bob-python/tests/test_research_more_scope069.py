import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_more_scope_fixture069 as f
class ScopedMore(unittest.TestCase):
 def test_provider_failure_never_widens(self):
  import research_more_scope069 as m,research_more054,source_switch058
  row={"kind":"web","url":f.URLS[0],"excerpts":["Masa silnika Vega wynosi 5 kg w fikcyjnym przykładzie testowym."],"citation_indexes":[0]}
  a=research_more054.anchor(f.QUERY,[f.URLS[0]],[row]);a["research_provider061"]="wiki"
  with patch.object(source_switch058,"run",side_effect=public_web.RateLimit("synthetic")),patch.object(web_search,"search",side_effect=AssertionError),patch.object(public_web,"read_url",side_effect=AssertionError):
   answer,kept=m.run(a,research_more054.saved(a))
   self.assertIn(f.HELD,answer);self.assertEqual(kept["read_sources"],[row]);self.assertEqual(kept["research_round"],2)
  for scope,u in (("wiki",f.URLS[0]),("github","https://github.com/example/demo"),("stack","https://stackoverflow.com/questions/123/example"),("crossref","https://doi.org/10.1000/demo")):
   self.assertTrue(m.allowed(scope,u));self.assertFalse(m.allowed(scope,f.TRAP))
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(web_search,"specialized",side_effect=f.specialized) as sp,patch.object(public_web,"read_url",side_effect=f.read) as r:
    state.action("chat_send",{"text":f.Q});state.action("chat_send",{"text":f.SWITCH});state.action("chat_send",{"text":f.SELECT})
    result=state.action("chat_send",{"text":f.MORE});self.assertIn(f.EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[f.URLS[1]])
    result=state.action("chat_send",{"text":f.MORE});self.assertIn(f.HELD,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[f.URLS[1]])
    result=state.action("chat_send",{"text":f.MORE});self.assertIn(f.LIMIT,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[f.URLS[1]])
    self.assertEqual(s.call_count,1);self.assertEqual(sp.call_count,3);self.assertEqual([x.args[0] for x in r.call_args_list],[f.GENERAL]+f.URLS+[f.DECOY])
   mem.db.close()
if __name__=="__main__":unittest.main()
