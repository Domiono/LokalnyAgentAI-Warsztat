import tempfile,unittest,copy
from unittest.mock import patch
import gui,web_search,public_web,research_stop059 as stop,research_checkpoint068 as checkpoint
from agent import Workspace,Memory
from research_checkpoint_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Checkpoint068(unittest.TestCase):
 def test_cancel_after_completed_body_restore_and_explicit_continue(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   previews=[]
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    with self.assertRaises(stop.Cancelled) as error,stop.observe(lambda _:None,lambda:bool(previews)):
     s.chat.send(Q,preview=previews.append)
    a=error.exception.checkpoint;self.assertEqual(a["sources"],URLS[:1])
    text,a=checkpoint.result(a);self.assertIn(STOPPED,text);self.assertIn(BODY[0],text);self.assertNotIn(BODY[1],text)
    s.chat.result(text,anchor=a)
    restored=s.action("chat_send",{"text":RESUME});self.assertIn(RESUMED,restored["answer"]);self.assertEqual(s.chat.last_anchor()["read_sources"],a["read_sources"]);self.assertEqual(get.call_count,1);self.assertEqual(rd.call_count,1)
    more=s.action("chat_send",{"text":MORE});self.assertIn(BODY[1],more["answer"]);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_before_complete_no_partial_preview_or_checkpoint(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());reads=[]
   def block(u):reads.append(u);return read(u)
   with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=block),self.assertRaises(stop.Cancelled) as error,stop.observe(lambda _:None,lambda:bool(reads)):
    s.chat.send(Q)
   self.assertIsNone(error.exception.checkpoint);mem.db.close()
 def test_invalid_cached_indices_not_restored(self):
  c=checkpoint.Capture(QUERY);c.remember({"kind":"web","url":URLS[0],"excerpts":[BODY[0]],"citation_indexes":[7]});self.assertIsNone(c.anchor())
