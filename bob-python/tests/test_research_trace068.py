import copy,tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web
import research_trace068 as t
from research_trace_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Trace(unittest.TestCase):
 def test_actual_natural_cursor_and_explicit_refresh(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as searches,patch.object(public_web,"read_url",side_effect=read) as reads:
    first=s.action("chat_send",{"text":Q});self.assertIn(CONFLICT,first["answer"])
    choice=s.action("chat_send",{"text":ASK});self.assertIn(CHOICE_EXPECTED,choice["answer"]);self.assertIn("5 kg [S1]",choice["answer"]);self.assertIn("7 kg [S2]",choice["answer"])
    a=s.chat.last_anchor();self.assertIn(t.KEY,a);self.assertEqual(len(a[t.KEY]["proof"]),2)
    resolved=s.action("chat_send",{"text":CHOOSE});self.assertIn(RESOLVE_EXPECTED,resolved["answer"]);self.assertIn(NUMERIC[1],resolved["answer"]);self.assertNotIn(NUMERIC[0],resolved["answer"]);self.assertNotIn(t.KEY,s.chat.last_anchor())
    second=s.action("chat_send",{"text":SECOND});self.assertIn(SOURCE_EXPECTED,second["answer"]);self.assertIn(NUMERIC[1],second["answer"])
    certain=s.action("chat_send",{"text":CERTAIN});self.assertIn(CERTAIN_EXPECTED,certain["answer"]);self.assertIn(CONFLICT,certain["answer"]);self.assertNotIn("99 kg",certain["answer"])
    self.assertEqual(searches.call_count,1);self.assertEqual(reads.call_count,2)
    fresh=s.action("chat_send",{"text":FRESH});self.assertIn("Ponowny odczyt tego samego publicznego źródła",fresh["answer"]);self.assertEqual(searches.call_count,1);self.assertEqual(reads.call_count,3)
   mem.db.close()
 def test_cursor_tamper_and_visibility(self):
  import goal_public_research068 as m
  with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
   previous,a=m.run(Q,QUERY,"natural")
  prompt,prepared=t.run(a,previous,t.request(ASK,a));self.assertIn(CHOICE_EXPECTED,prompt)
  bad=copy.deepcopy(prepared);bad[t.KEY]["proof"][0]["quote_digest"]="0"*64
  self.assertEqual(t.run(bad,prompt,t.request(CHOOSE,bad))[0],t.HOLD)
  self.assertEqual(t.run(prepared,"Inna odpowiedź",t.request(CHOOSE,prepared))[0],t.HOLD)
  answer,_=t.run(prepared,prompt,t.request("Skąd 7 kg?",prepared));self.assertIn(NUMERIC[1],answer);self.assertNotIn(NUMERIC[0],answer)
  self.assertEqual(t.run(a,"Niezwiązane pytanie o 7 kg.",t.request(ASK,a))[0],t.HOLD)
  self.assertIsNone(t.request("Odśwież źródło S2",a))
  # No actual source context -> no fabricated trace.
  self.assertIsNone(t.request(ASK,{"kind":"web"}))
 def test_actual_derived_difference(self):
  import research_measure_fixture067 as f
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as searches,patch.object(public_web,"read_url",side_effect=f.read) as reads:
    s.action("chat_send",{"text":f.Q})
    diff=s.action("chat_send",{"text":f.FOLLOW});self.assertIn(f.EXPECTED,diff["answer"])
    derived=s.action("chat_send",{"text":ASK});self.assertIn("To różnica obliczona lokalnie",derived["answer"]);self.assertIn(f.BODY[0],derived["answer"]);self.assertIn(f.BODY[1],derived["answer"])
    self.assertEqual(searches.call_count,2);self.assertEqual(reads.call_count,2)
    # Recreate exact preceding arithmetic answer without another web read.
    s.action("chat_send",{"text":f.FOLLOW})
    val=s.action("chat_send",{"text":"Skąd 7.5 kg?"});self.assertIn("To wartość wejściowa",val["answer"]);self.assertIn(f.BODY[0],val["answer"]);self.assertNotIn(f.BODY[1],val["answer"])
    self.assertEqual(reads.call_count,2)
   mem.db.close()
