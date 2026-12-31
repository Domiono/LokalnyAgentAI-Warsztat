import unittest,tempfile
from unittest.mock import patch
from research_recovery_fixture065 import *
import web_search,research_recovery065 as a
class ResearchRecovery(unittest.TestCase):
 def test_automatic_recovery(self):
  with patch.object(web_search,"search",side_effect=search) as s,patch.object(web_search,"specialized",side_effect=specialized) as f,patch.object(public_web,"read_url",side_effect=read) as r:
   answer,urls,rows=a.run(Q,QUERY)
   self.assertIn(EXPECTED,answer);self.assertEqual(urls,[URL]);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
   self.assertEqual(s.call_count,1);self.assertEqual(f.call_count,1)
 def test_no_retry_of_existing_limited_provider(self):
  found={"provider":"Wyszukiwanie ogólne niedostępne. Wyniki tylko z polskiej Wikipedii","links":[{"url":DECOY,"label":"QA"}]}
  with patch.object(web_search,"search",return_value=found),patch.object(web_search,"specialized",side_effect=AssertionError("unexpected retry")),patch.object(public_web,"read_url",side_effect=read):
   _,links,_=a.run(Q,QUERY);self.assertEqual(links,[])
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search),patch.object(web_search,"specialized",side_effect=specialized),patch.object(public_web,"read_url",side_effect=read):
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[URL])
   mem.db.close()
