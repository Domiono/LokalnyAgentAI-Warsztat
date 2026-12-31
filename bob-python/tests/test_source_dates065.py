import unittest,tempfile
from unittest.mock import patch
from source_dates_fixture065 import *
import source_dates065 as a,web_search
class Dates(unittest.TestCase):
 def test_metadata_safety(self):
  self.assertEqual(read(URLS[0])["source_dates065"],{"published":{"days":["2026-03-01"],"invalid":False},"updated":{"days":["2026-04-02"],"invalid":False}})
  self.assertEqual(read(URLS[1])["source_dates065"]["published"]["days"],["2026-01-01","2026-01-02"])
  self.assertTrue(read(URLS[1])["source_dates065"]["updated"]["invalid"])
  for p in ("2026-02-31","2026-01-01T99:01:00Z","2026-01-01T10:00:00+15:00","2026-01-01 unknown"):self.assertIsNone(a.day(p))
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn("niejednoznaczna deklaracja (2026-01-01, 2026-01-02)",result["answer"])
    self.assertNotIn("2030",result["answer"]);self.assertEqual(result["history"][-1]["sources"],URLS)
    result=state.action("chat_send",{"text":"Kiedy opublikowano S2?"});self.assertNotIn(EXPECTED,result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_plain_no_metadata(self):
  self.assertNotIn("source_dates065",public_web.extract(HTMLS[0].encode(),URLS[0],"text/plain"))
 def test_malformed_anchor(self):
  self.assertIn("Nie potwierdziłem",a.answer({"kind":"research","sources":URLS,"read_sources":[{},{}]},0))
