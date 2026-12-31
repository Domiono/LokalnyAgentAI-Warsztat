import unittest,tempfile
from unittest.mock import patch
from research_followanswer_fixture065 import *
import web_search,research_followanswer065 as a
class FollowAnswer(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn("[S2]",result["answer"]);self.assertIn("[S3]",result["answer"]);self.assertNotIn("[S1]",result["answer"])
    self.assertEqual(result["history"][-1]["sources"],URLS)
    result=state.action("chat_send",{"text":OTHER});self.assertIn("razem dopasowano 1/2",result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,3)
   mem.db.close()
 def test_no_anchor(self):
  self.assertIsNone(a.request(FOLLOW,{"kind":"web"}))
  self.assertIn("Najpierw",a.answer(None,a.request(OTHER,None)))
