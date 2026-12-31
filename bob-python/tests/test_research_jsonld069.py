import unittest,tempfile
from unittest.mock import patch
from research_jsonld_fixture069 import *
import web_search
class JsonLd(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});initial=state.chat.last_anchor()
    result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn("Aktualizacja: 2025-04-02 (deklaracja strony; JSON-LD)",result["answer"])
    self.assertIn("niejednoznaczna deklaracja (2025-01-01, 2025-02-01)",result["answer"])
    self.assertNotIn("209",result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    self.assertEqual(initial["read_sources"],state.chat.last_anchor()["read_sources"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_exact_identity_and_context_guards(self):
  import source_jsonld069 as l
  url=URLS[0]
  def add(obj):d={};l.collect(d,json.dumps(obj),url);return d
  base={"@context":"https://schema.org","@type":"Article","url":url,"datePublished":"2025-01-01"}
  self.assertEqual(add(base)["published"]["days"],["2025-01-01"])
  for replacement in [
    {"url":URLS[1]}, {"url":url+"?token=x"}, {"url":url+"#article"},
    {"@type":"Organization"}, {"@context":{"datePublished":"https://example.org/fake"}},
    {"mainEntityOfPage":URLS[1]}, {"mainEntityOfPage":{"@id":url,"@context":"https://example.org/context"}}]:
   self.assertEqual(add({**base,**replacement}),{})
  self.assertEqual(add({"@context":"https://schema.org","@graph":[{**base,"@context":"https://schema.org"}]}),{})
  self.assertTrue(add({**base,"datePublished":"invalid"})["published"]["invalid"])
  self.assertEqual(add({**base,"padding":"a"*l.CAP}),{})
  self.assertNotIn("source_dates065",public_web.extract(html(0).encode(),url,"text/plain"))
 def test_date_rank_conflict_not_promoted(self):
  import source_freshness067
  a,b=[read(u) for u in URLS]
  self.assertEqual(source_freshness067.rank(a,"2026-01-01"),"2025-04-02")
  self.assertEqual(source_freshness067.rank(b,"2026-01-01"),"")
  self.assertNotIn("UNVERIFIED"," ".join(a["evidence"]))
