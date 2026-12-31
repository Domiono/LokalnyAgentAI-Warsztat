import tempfile,unittest
from unittest.mock import patch
from research_linkfacet_fixture067 import *
import web_search,research_linkfacet067 as r
class LinkFacet067(unittest.TestCase):
 def test_state_follow_relevant_same_origin(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],URLS[:1])
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,two["answer"]);self.assertIn(BODY[1],two["answer"]);self.assertEqual(two["history"][-1]["sources"],URLS[1:]);self.assertEqual(get.call_count,1);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_failure_fallback_does_not_reread(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  target="https://example.net/result"
  def find(q):return search(q) if q==QUERY else {"provider":"Synthetic QA","links":[{"url":URLS[1]},{"url":target}]}
  def reader(u):
   if u==URLS[1]:return public_web.extract(b"<p>Unrelated information from a synthetic page.</p>",u)
   if u==target:return public_web.extract(("<p>"+BODY[1]+"</p>").encode(),u)
   return read(u)
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=find) as get,patch.object(public_web,"read_url",side_effect=reader) as rd:
    s.action("chat_send",{"text":Q});two=s.action("chat_send",{"text":FOLLOW});self.assertEqual(two["history"][-1]["sources"],[target]);self.assertEqual(get.call_count,2);self.assertEqual([x.args[0] for x in rd.call_args_list],[*URLS,target])
   mem.db.close()
