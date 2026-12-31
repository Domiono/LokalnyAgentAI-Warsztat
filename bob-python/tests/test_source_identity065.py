import unittest,tempfile
from unittest.mock import patch
from source_identity_fixture065 import *
import web_search,source_identity065 as a
class Identity(unittest.TestCase):
 def test_metadata(self):
  i=read(URLS[0])["source_identity065"];self.assertEqual(a.single(i,"canonical"),CANON);self.assertEqual(a.single(i,"site_name"),"Gamma Media")
  self.assertIsNone(a.single(read(URLS[2])["source_identity065"],"canonical"))
  self.assertIsNone(a.single(a.normalized({"canonical":{"values":["https://example.com/login"],"invalid":False}},URLS[0]),"canonical"))
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn("Wspólna deklarowana nazwa witryny: [S1], [S2]",result["answer"])
    self.assertEqual(result["history"][-1]["sources"],URLS);self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,3)
   mem.db.close()
