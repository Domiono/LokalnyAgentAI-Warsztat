import tempfile,unittest
from unittest.mock import patch
from research_reuse_fixture067 import *
import web_search,research_reuse067 as r,research_refine061
class Reuse067(unittest.TestCase):
 def test_state_cached_aspect_and_missing_search(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],URLS[:1])
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,two["answer"]);self.assertIn(BODY[1],two["answer"]);self.assertEqual(get.call_count,1);self.assertEqual(rd.call_count,1);self.assertEqual(two["history"][-1]["sources"],URLS[:1])
    three=s.action("chat_send",{"text":MISS});self.assertIn(BODY[2],three["answer"]);self.assertEqual([x.args[0] for x in get.call_args_list],[QUERY,QUERY2]);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_never_metadata_or_cross_topic_or_scope(self):
  plan=("silnik Gamma","silnik Gamma licencja",None)
  base={"kind":"research","sources":URLS[:1],"read_sources":[{"kind":"web","url":URLS[0],"excerpts":[BODY[0],BODY[1]],"citation_indexes":[0]}]}
  self.assertIsNone(r.answer(base,plan))
  base["read_sources"][0]["body_indexes"]=[0,1];self.assertIn(BODY[1],r.answer(base,plan))
  self.assertIsNone(r.answer(base,("silnik Delta","silnik Delta licencja",None)))
  self.assertIsNone(r.answer(base,("silnik Gamma","silnik Gamma licencja","example.com")))
