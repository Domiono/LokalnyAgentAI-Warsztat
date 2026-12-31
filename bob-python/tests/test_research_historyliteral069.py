import unittest,tempfile
from unittest.mock import patch
from research_historyliteral_fixture069 import *
import web_search
class HistoryLiteral(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=AssertionError("No online search")) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    def turn(q):return state.action("chat_send",{"text":q})["answer"]
    turn("Otworz "+URLS[0]); first=state.chat.last_anchor()
    a=turn(Q);self.assertIn(HOLD,a);self.assertNotIn(METADATA,a);self.assertNotIn(REVERSE,a);self.assertNotIn(SPLIT,a)
    self.assertEqual(state.chat.last_anchor(),first)
    view=state.action("browser066",{"op":"open","address":URLS[1]});state.action("browser066",{"op":"share","id":view["entry"]["id"]});second=state.chat.last_anchor()
    a=turn(Q);self.assertIn(SUCCESS,a);self.assertIn(GOOD,a);self.assertNotIn(REVERSE,a);self.assertNotIn(SPLIT,a);self.assertNotIn(METADATA,a)
    self.assertEqual(second,state.chat.last_anchor())
    a=turn(BAD);self.assertIn(MALFORMED,a)
    a=turn(H);self.assertIn(SUCCESS,a);self.assertIn(GOOD,a);self.assertNotIn(REVERSE,a);self.assertNotIn(SPLIT,a);self.assertNotIn(METADATA,a)
    self.assertEqual(state.chat.last_anchor()["sources"],[URLS[1]])
    self.assertIn(HOLD,turn(MISSING));self.assertEqual(state.chat.last_anchor()["sources"],[])
    self.assertEqual(s.call_count,0);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_exact_constraints_and_provenance(self):
  import page_evidence as p
  rows=["Warm cache works on 4 GB.","Cache warm works on 4 GB.","The źródło publiczne is shown.","warm cache 14 GB","warm cache 4 GB","warm-cache 4 GB"]
  row={"kind":"web","url":URLS[0],"excerpts":rows,"page_body_indexes069":[0,1,2,3,5]}
  for q,expected in [('"warm cache" 4 GB',[rows[0]]),('"zrodlo publiczne"',[]),('"źródło publiczne"',[rows[2]]),('"warm cache" "cache warm"',[]),('"warm-cache" 4 GB',[rows[5]])]:
   self.assertEqual(p._literal_rows(row,q),expected,q)
  self.assertEqual(p._literal_rows({"kind":"web","url":URLS[0],"excerpts":rows},'"warm cache"'),[])
  research={"kind":"web","url":URLS[1],"excerpts":rows,"citation_indexes":[0],"body_indexes":[0,1,2,3,5]}
  self.assertEqual(p._literal_rows(research,'"warm cache" 4 GB'),[rows[0]])
  self.assertEqual(p._literal_rows({**row,"page_body_indexes069":[99]},'"warm cache"'),[])
  self.assertEqual(p.command('Znajdź na tej stronie „źródło publiczne”'),'"źródło publiczne"')
  self.assertEqual(p.history_command('Przeszukaj zapisane strony „źródło publiczne”'),'"źródło publiczne"')
