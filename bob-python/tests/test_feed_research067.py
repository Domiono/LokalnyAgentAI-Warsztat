import tempfile,unittest
from unittest.mock import patch
from feed_research_fixture067 import *
import web_search,feed_research067 as r
class FeedResearch067(unittest.TestCase):
 def test_state_topic_actual_articles(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(public_feed058,"fetch",side_effect=fetch) as ff,patch.object(web_search,"search",side_effect=AssertionError("unexpected external search")) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertIn("nie odczytałem artykułu",one["answer"]);self.assertEqual(rd.call_count,0)
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,two["answer"]);self.assertIn(BODY[1],two["answer"]);self.assertIn(BODY[3],two["answer"]);self.assertNotIn(BODY[2],two["answer"]);self.assertEqual(two["history"][-1]["sources"],SELECTED);self.assertEqual([x.args[0] for x in rd.call_args_list],READS);self.assertEqual(ff.call_count,1);get.assert_not_called()
   mem.db.close()
 def test_no_match_private_hold(self):
  data=fetch(FEED);a={"kind":"search","scope":"feed","query":FEED,"links":data["links"]}
  with patch.object(public_web,"read_url",return_value=public_web.extract(b"<p>Not related to a requested topic whatsoever.</p>",URLS[1])) as rd:
   answer,kept=r.run(a,"nowej wystawie");self.assertIs(kept,a);self.assertIn("Nie potwierdziłem pasującego tekstu",answer)
  with patch.object(public_web,"read_url") as rd:
   self.assertEqual(r.run(a,"moje konto")[0],r.HOLD);rd.assert_not_called()
