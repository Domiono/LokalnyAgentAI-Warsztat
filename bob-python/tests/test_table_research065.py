import unittest,tempfile
from unittest.mock import patch
from table_research_fixture065 import *
import web_search,table_research065 as a
class TableResearch(unittest.TestCase):
 def test_selection(self):
  spec=a.request(Q);self.assertEqual(a.select(read(READS[0]),*spec)["value"],"16 GB")
  self.assertIsNone(a.select(read(READS[1]),*spec))
  page=read(READS[0]);page["table_capture"]["limited"]=True;self.assertIsNone(a.select(page,*spec))
  self.assertEqual(a.request(BAD),())
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS)
    self.assertNotIn("9999",result["answer"]);self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected network")):
    self.assertIn("Nie wysyłam prywatnego",state.action("chat_send",{"text":BAD})["answer"])
   mem.db.close()
