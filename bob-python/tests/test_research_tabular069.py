import unittest,tempfile
from unittest.mock import patch
from research_tabular_fixture069 import *
import web_search
class TableNatural(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"])
    self.assertIn("„7 kg”",result["answer"]);self.assertNotIn("99 kg",result["answer"])
    a=state.chat.last_anchor();self.assertEqual(a["sources"],URLS[:2]);self.assertTrue(all(not row["citation_indexes"] for row in a["read_sources"]))
    result=state.action("chat_send",{"text":FOLLOW});self.assertIn(NEXT,result["answer"]);self.assertIn("„120 W”",result["answer"])
    result=state.action("chat_send",{"text":MISSING});self.assertNotIn("99 km",result["answer"]);self.assertIn("Nie znalazłem",result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,3)
   mem.db.close()
 def test_exact_row_and_no_cross_row_join(self):
  import research_table_rows069 as t
  a=read(URLS[0])["table_capture"]
  self.assertEqual(len(t.matches(a,QUERY)),1)
  self.assertFalse(t.matches(a,"masa moc Silnik Vega"))
  self.assertFalse(t.matches(a,"masa Silnik Vega 99 kg"))
  self.assertFalse(t.matches({**a,"limited":True},QUERY))
  self.assertFalse(t.matches({**a,"skipped":1},QUERY))
  self.assertFalse(t.matches(read(URLS[2])["table_capture"],QUERY))
  self.assertFalse(t.matches(a,"dlugosc Silnik Vega"))
