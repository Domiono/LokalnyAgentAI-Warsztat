import tempfile,unittest
from unittest.mock import patch
from browser_savedsource_fixture067 import *
import web_search
class SavedBrowser067(unittest.TestCase):
 def test_state_saved_source_no_network_and_stale(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});row=one["history"][-1]
    self.assertEqual(row["saved_browser067"],[1])
    req={"op":"source067","message":row["saved_browser_message067"],"number":1,"url":URL}
    view=s.action("browser066",req);self.assertEqual(view["entry"]["address"],URL);self.assertIn(BODY,view["entry"]["text"]);self.assertIn(EXPECTED,view["entry"]["text"]);self.assertEqual(view["entry"]["links"],[{"url":"https://example.com/manual","label":"Instrukcja"}])
    bad=s.action("browser066",{**req,"message":req["message"]-1});self.assertEqual(bad["entry"],view["entry"]);self.assertIn("Poprzedni odczyt pozostaje",bad["message"])
    share=s.action("browser066",{"op":"share","id":view["entry"]["id"]});self.assertIn(BODY,share["chat"]["answer"]);self.assertEqual(rd.call_count,1);self.assertEqual(get.call_count,1)
    stale=s.action("browser066",req);self.assertIn("Poprzedni odczyt pozostaje",stale["message"])
   mem.db.close()
