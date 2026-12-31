import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_refresh_set_fixture069 as f
class RefreshSet(unittest.TestCase):
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected model")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   read,seen=f.reader()
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=read):
    r=state.action("chat_send",{"text":f.Q});self.assertIn(f.CONFLICT,r["answer"])
    r=state.action("chat_send",{"text":f.REFRESH});self.assertIn(f.EXPECTED,r["answer"]);self.assertIn(f.NUMERIC[0],r["answer"]);self.assertIn("Powtórzony tekst",r["answer"]);self.assertEqual(r["history"][-1]["sources"],f.URLS)
    r=state.action("chat_send",{"text":f.REPORT});self.assertIn("Przygotowałem lokalny raport",r["answer"])
    r=state.action("chat_send",{"text":f.REFRESH});self.assertIn(f.MISSING,r["answer"]);self.assertEqual(r["history"][-1]["sources"],f.URLS)
    self.assertEqual(seen,f.URLS+[f.URLS[1]]*2);self.assertEqual(s.call_count,1)
   mem.db.close()
if __name__=="__main__":unittest.main()
