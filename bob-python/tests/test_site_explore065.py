import unittest,tempfile
from unittest.mock import patch
from site_explore_fixture065 import *
import web_search,site_explore065 as a,page_evidence
class Explore(unittest.TestCase):
 def test_bounded_exploration(self):
  parent=page_evidence.anchor(read(READS[0]));parent["links"]+=[{"url":"https://example.org/secret","label":"instrukcja montazu"},{"url":"https://example.com/konto","label":"instrukcja montazu"}]
  with patch.object(public_web,"read_url",side_effect=read) as r:
   answer,anchor=a.run(parent,a.request(FOLLOW))
   self.assertIn(EXPECTED,answer);self.assertEqual(anchor["sources"],[URLS[1],URLS[3]])
   self.assertEqual([x.args[0] for x in r.call_args_list],[URLS[1],URLS[3],URLS[2]])
 def test_privacy(self):
  parent=page_evidence.anchor(read(READS[0]))
  with patch.object(public_web,"read_url",side_effect=AssertionError("unexpected network")):
   self.assertIn("Nie wysyłam prywatnego",a.run(parent,a.request(BAD))[0])
   self.assertIn("Najpierw",a.run(None,a.request(FOLLOW))[0])
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=AssertionError("unexpected search")),patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertEqual(result["history"][-1]["sources"],[URLS[1],URLS[3]])
    self.assertEqual(r.call_count,4)
   mem.db.close()
