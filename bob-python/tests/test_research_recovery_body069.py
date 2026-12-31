import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web,research_audit059,research_more054,research_recovery_body_fixture069 as f
from agent import Workspace,Memory
class RecoveryBody(unittest.TestCase):
 def test_actual_recovery_and_follow(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected model inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(web_search,"specialized",side_effect=f.specialized) as sp,patch.object(public_web,"read_url",side_effect=f.read) as r:
    result=state.action("chat_send",{"text":f.Q});self.assertIn(f.RESTRICTED,result["answer"])
    self.assertEqual(result["history"][-1]["sources"],f.URLS)
    result=state.action("chat_send",{"text":f.FOLLOW})
    self.assertIn(f.EXPECTED,result["answer"]);self.assertIn(f.DISTINCT,result["answer"])
    self.assertEqual(result["history"][-1]["sources"],f.URLS+f.REFS)
    result=state.action("chat_send",{"text":f.FOLLOW})
    self.assertIn("Nie znalazłem pasujących, bezpiecznych odnośników",result["answer"])
    self.assertEqual([x.args[0] for x in r.call_args_list],f.READS);self.assertEqual(s.call_count,1);self.assertEqual(sp.call_count,1)
   mem.db.close()
if __name__=="__main__":unittest.main()
