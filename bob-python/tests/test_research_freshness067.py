import tempfile,unittest
from unittest.mock import patch
from research_freshness_fixture067 import *
import web_search,source_freshness067 as f,research
class Freshness067(unittest.TestCase):
 def test_state_current_five_reads_recent_first(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],SELECTED);self.assertIn(EXPECTED,one["answer"]);self.assertIn("2026-12-01 (deklaracja strony)",one["answer"]);self.assertIn("Nie potwierdzam, że znalezione informacje są najnowsze",one["answer"]);self.assertNotIn("2099-12-31",one["answer"]);self.assertEqual(get.call_count,1);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_bad_dates_and_weak_not_promoted(self):
  def cap(p,u=None):return {"source_dates065":{"published":{"invalid":False,"days":[p]},**({"updated":{"invalid":False,"days":[u]}} if u else {})}}
  self.assertEqual(f.rank(cap("2020-01-01","2026-01-01"),"2026-12-31"),"2026-01-01")
  self.assertEqual(f.rank(cap("2026-01-01","2020-01-01"),"2026-12-31"),"")
  self.assertEqual(f.rank(cap("2099-01-01"),"2026-12-31"),"")
  events=[]
  answer,links,_=research.run(Q,"porcie sigma",search=lambda q:search(QUERY),reader=lambda u:public_web.extract(('<head><meta property="article:published_time" content="2026-12-20"></head><p>Sigma jest niepowiązanym tekstem testowym wyłącznie w tym przykładzie.</p>').encode(),u) if u==URLS[4] else read(u),prefer_full=True,freshness=True,preview=events.append)
  self.assertNotIn(URLS[4],links);self.assertEqual(len(events),5);self.assertIn("bez numeru źródła",events[0]["text"])
