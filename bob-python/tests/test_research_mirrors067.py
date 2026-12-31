import tempfile,unittest
from unittest.mock import patch
from research_mirrors_fixture067 import *
import web_search,research
class Mirrors067(unittest.TestCase):
 def test_state_distinct_full_evidence_priority(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],SELECTED);self.assertIn(EXPECTED,one["answer"]);self.assertIn(BODY[3],one["answer"]);self.assertIn(BODY[4],one["answer"]);self.assertNotIn("UNVERIFIED",one["answer"]);self.assertEqual(get.call_count,1);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_all_mirrors_fallback_and_preview(self):
  events=[]
  answer,links,_=research.run(Q,QUERY,search=lambda q:{"links":[{"url":u} for u in URLS[:3]]},reader=read,prefer_full=True,preview=events.append)
  self.assertEqual(links,URLS[:3]);self.assertIn("powtórzenie nie daje niezależnego potwierdzenia",answer.lower());self.assertIn("zachowane rezerwowo: 2",answer);self.assertIn("bez numeru źródła",events[1]["text"]);self.assertNotIn("[S",events[1]["text"])
