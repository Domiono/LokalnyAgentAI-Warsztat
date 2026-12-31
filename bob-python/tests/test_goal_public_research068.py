import unittest,tempfile,copy
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web,goal_public_research068 as m
from goal_public_fixture068 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class GoalPublic(unittest.TestCase):
 def test_actual_natural_and_explicit(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as searches,patch.object(public_web,"read_url",side_effect=read) as reads:
    first=s.action("chat_send",{"text":Q});self.assertIn(BODY,first["answer"])
    a=s.chat.last_anchor();self.assertEqual(a[m.KEY]["network"],"public_read");self.assertEqual(a[m.KEY]["last_step"]["status"],"verified")
    second=s.action("chat_send",{"text":Q});self.assertIn(EXPECTED,second["answer"]);self.assertIn(BODY,second["answer"]);self.assertEqual(searches.call_count,1);self.assertEqual(reads.call_count,1)
    b=s.chat.last_anchor();self.assertEqual(b[m.KEY]["network"],"none");self.assertEqual(b["sources"],[URL]);self.assertEqual(b[m.KEY]["verified_read"],a[m.KEY]["verified_read"])
    third=s.action("chat_send",{"text":Q});self.assertIn(EXPECTED,third["answer"]);self.assertEqual(searches.call_count,1)
    row=third["history"][-1]
    view=s.action("browser066",{"op":"source067","message":row["saved_browser_message067"],"number":1,"url":URL})
    self.assertEqual(view["entry"]["address"],URL);self.assertIn(BODY,view["entry"]["text"]);self.assertEqual(reads.call_count,1)
    fresh=s.action("chat_send",{"text":EXPLICIT});self.assertIn(BODY,fresh["answer"]);self.assertEqual(s.chat.last_anchor()[m.KEY]["network"],"public_read");self.assertEqual(searches.call_count,2);self.assertEqual(reads.call_count,2)
   mem.db.close()
 def test_cache_integrity_age_and_unsafe(self):
  with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
   _,a=m.run(Q,QUERY,"natural")
  at=a["read_sources"][0]["read_at_epoch_ms"]
  self.assertIsNotNone(m.cache(Q,QUERY,"natural",a,at+200))
  self.assertIsNone(m.cache(Q,QUERY,"natural",a,at+m.TTL_MS+1))
  self.assertIsNone(m.cache(Q,QUERY,"natural",a,at-1))
  corrupt=copy.deepcopy(a);corrupt["read_sources"][0]["excerpts"][0]="Falownik Sigma działa przez całkiem inną fikcyjną zmianę."
  self.assertIsNone(m.cache(Q,QUERY,"natural",corrupt,at))
  self.assertIsNone(m.cache(EXPLICIT,QUERY,"explicit",a,at))
  with patch.object(web_search,"search",side_effect=AssertionError("unauthorized network")):
   self.assertEqual(m.run(Q,"inny temat","natural"),(m.HOLD,None))
   self.assertEqual(m.run("Przeszukaj internet moje konto","moje konto","explicit"),(m.HOLD,None))
 def test_partial_not_verified(self):
  def unrelated(u):return public_web.extract(b"<title>falownik Sigma</title><p>Unrelated factual example with no matching body content.</p>",u)
  with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=unrelated):
   text,a=m.run(Q,QUERY,"natural")
  self.assertIn("Nie znalazłem pasującego tekstu",text);self.assertEqual(a[m.KEY]["last_step"]["status"],"inconclusive")
  self.assertIsNone(m.cache(Q,QUERY,"natural",a,10))
 def test_existing_recovery_verified(self):
  import research_recovery_fixture065 as f
  with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(web_search,"specialized",side_effect=f.specialized) as retry,patch.object(public_web,"read_url",side_effect=f.read) as rd:
   answer,a=m.run(f.Q,f.QUERY,"natural")
  self.assertIn(f.EXPECTED,answer);self.assertEqual(a["sources"],[f.URL]);self.assertEqual(a[m.KEY]["last_step"]["status"],"verified")
  self.assertEqual([x.args[0] for x in rd.call_args_list],f.READS);self.assertEqual(s.call_count,1);self.assertEqual(retry.call_count,1)
