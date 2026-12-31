import copy,tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web
import research_synthesis068 as s
import goal_public_research068 as m
from research_synthesis_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Synthesis(unittest.TestCase):
 def test_actual_natural_current_unknown(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");st=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as searches,patch.object(public_web,"read_url",side_effect=read) as reads:
    first=st.action("chat_send",{"text":Q});a=st.chat.last_anchor()
    self.assertEqual(a[s.KEY]["state"],"conflicting");self.assertIn(CONFLICT,first["answer"])
    self.assertEqual(a[m.KEY]["last_step"]["evidence"]["comparison"],a[s.KEY]);self.assertEqual(a[m.KEY]["last_step"]["status"],"inconclusive")
    self.assertNotIn("99 kg",first["answer"]);self.assertIn(NUMERIC[0],first["answer"]);self.assertIn(NUMERIC[1],first["answer"])
    # The earlier chosen citations alone had no comparable numbers. Synthesis used further indexed visible body.
    import research_audit059
    self.assertEqual([research_audit059.quoted(x)[0] for x in a["read_sources"]],INTRO)
    self.assertEqual(searches.call_count,1);self.assertEqual(reads.call_count,2)
    again=st.action("chat_send",{"text":Q});b=st.chat.last_anchor();self.assertEqual(b[s.KEY]["time"],"cached_not_current");self.assertIn(CONFLICT,again["answer"]);self.assertIn(NUMERIC[0],again["answer"]);self.assertEqual(searches.call_count,1);self.assertEqual(reads.call_count,2)
    explicit=st.action("chat_send",{"text":EXPLICIT});self.assertIn(CONFLICT,explicit["answer"]);self.assertEqual(searches.call_count,2);self.assertEqual(reads.call_count,4)
    for _ in range(2):
     cur=st.action("chat_send",{"text":CURRENT});c=st.chat.last_anchor();self.assertEqual(c[s.KEY]["time"],"current_unconfirmed");self.assertEqual(c[m.KEY]["network"],"public_read");self.assertIn(CURRENT_NOTE,cur["answer"]);self.assertEqual(c[m.KEY]["last_step"]["status"],"inconclusive");self.assertIn("2025-01-02",cur["answer"])
    unknown=st.action("chat_send",{"text":UNKNOWN});u=st.chat.last_anchor();self.assertEqual(u[s.KEY]["state"],"unknown");self.assertEqual(u[m.KEY]["last_step"]["status"],"inconclusive")
    self.assertEqual([x.args[0] for x in searches.call_args_list],[QUERY,"masa silnika Vega",CURRENT_Q,CURRENT_Q,UNKNOWN_Q]);self.assertEqual(reads.call_count,9)
   mem.db.close()
 def test_provenance_numeric_agreement_unknown(self):
  def row(u,body,canonical=None):
   r={"kind":"web","url":u,"excerpts":[body],"citation_indexes":[0]}
   if canonical:r["source_identity065"]={"canonical":{"values":[canonical],"invalid":False}}
   return r
  def anchor(a,b):return {"kind":"research","sources":URLS,"read_sources":[a,b]}
  a=row(URLS[0],NUMERIC[0]);b=row(URLS[1],NUMERIC[0].replace("5 kg","5,0 kg"))
  data,_,report=s.assess(anchor(a,b),QUERY);self.assertEqual(data["state"],"agreement");self.assertIn("niezależność wydawców niepotwierdzona",report)
  a=row(URLS[0],NUMERIC[0],URLS[0]);b=row(URLS[1],NUMERIC[0].replace("5 kg","5,0 kg"),URLS[0])
  data,_,_=s.assess(anchor(a,b),QUERY);self.assertEqual(data["state"],"shared");self.assertEqual(data["declared_related_pairs"],[[1,2]])
  data,_,_=s.assess(anchor(row(URLS[0],NUMERIC[0]),row(URLS[1],NUMERIC[0])),QUERY);self.assertEqual(data["state"],"shared");self.assertEqual(data["repeated_pairs"],[[1,2]])
  # No citation/body index, no proof even if text looks relevant.
  a["citation_indexes"]=[];b["citation_indexes"]=[]
  data,_,_=s.assess(anchor(a,b),QUERY);self.assertEqual(data["state"],"unknown")
 def test_cache_corrupt_later_body(self):
  with patch.object(web_search,"search",side_effect=search),patch.object(public_web,"read_url",side_effect=read):
   _,a=m.run(Q,QUERY,"natural")
  at=a["read_sources"][0]["read_at_epoch_ms"]
  bad=copy.deepcopy(a)
  parts=bad["read_sources"][1]["excerpts"];parts[parts.index(NUMERIC[1])]=NUMERIC[1].replace("7 kg","5 kg")
  self.assertIsNone(m.cache(Q,QUERY,"natural",bad,at+1))
 def test_optional_live_smoke_verdict_synthetic_only(self):
  import live_public_source068 as live,io,contextlib
  def fake(u):
   return public_web.extract(b"<title>JSON</title><p>JSON is described in this fictional documentation sample for a unit test only.</p>",u)
  with patch.object(public_web,"read_url",side_effect=fake) as rd,contextlib.redirect_stdout(io.StringIO()) as out:
   self.assertEqual(live.run(),0);self.assertEqual([x.args[0] for x in rd.call_args_list],live.URLS);self.assertIn('"live_verified": true',out.getvalue())
  def partial(u):
   if u==live.URLS[1]:raise OSError("fictional failure")
   return fake(u)
  with patch.object(public_web,"read_url",side_effect=partial),contextlib.redirect_stdout(io.StringIO()) as out:
   self.assertEqual(live.run(),1);self.assertIn("LIVE_UNVERIFIED",out.getvalue())
