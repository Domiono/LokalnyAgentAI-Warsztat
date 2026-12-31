import unittest,tempfile
from unittest.mock import patch
from research_literalphrase_fixture069 import *
import web_search
class LiteralPhrase(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertEqual(state.chat.last_anchor()["sources"],[URLS[1]])
    self.assertIn(EXACT,result["answer"]);self.assertNotIn(BODY[0],result["answer"]);self.assertNotIn(BODY[2],result["answer"])
    a=state.chat.last_anchor();result=state.action("chat_send",{"text":FOLLOW});self.assertIn(EXACT,result["answer"]);self.assertEqual(a["read_sources"],state.chat.last_anchor()["read_sources"])
    result=state.action("chat_send",{"text":BADFOLLOW});self.assertIn("Nie znalazłem",result["answer"]);self.assertNotIn(EXACT,result["answer"])
    result=state.action("chat_send",{"text":Q2});self.assertIn("Nie potwierdzam odpowiedzi",result["answer"])
    self.assertNotIn("UNVERIFIED",result["answer"]);self.assertNotIn(ACCENT,result["answer"])
    self.assertEqual([x.args[0] for x in s.call_args_list],[QUERY,QUERY2]);self.assertEqual(r.call_count,6)
   mem.db.close()
 def test_exact_unicode_and_query_guard(self):
  import research,research_numbers066 as n,research_literal_phrase069 as l
  self.assertEqual(research.query('Co to jest „żółty silnik”?'),'"żółty silnik"')
  self.assertEqual(research.explicit_read_query('Przeszukaj internet «żółty silnik»'),'"żółty silnik"')
  self.assertIsNone(research.query('Co to jest "warm cache?'))
  self.assertEqual(research.explicit_read_query('Przeszukaj internet "warm cache'),"")
  self.assertTrue(n.permits('Żółty silnik opisano w instrukcji.',n.constraints('"żółty silnik"')))
  for bad in ['zolty silnik','silnik żółty','żółty szybki silnik','przeżółty silnik','żółty silnikowy']:
   self.assertFalse(n.permits(bad,n.constraints('"żółty silnik"')),bad)
  self.assertFalse(n.permits("warm cache",n.constraints('"warm cache" "cold start"')))
  self.assertTrue(n.permits("Warm  cache i cold start",n.constraints('"warm cache" "cold start"')))
  self.assertFalse(n.permits("warm cache",n.constraints('"warm cache')))
