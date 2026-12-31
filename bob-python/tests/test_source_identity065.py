import unittest,tempfile
from unittest.mock import patch
from source_identity_fixture065 import *
import web_search,source_identity065 as a
class Identity(unittest.TestCase):
 def test_metadata(self):
  i=read(URLS[0])["source_identity065"];self.assertEqual(a.single(i,"canonical"),CANON);self.assertEqual(a.single(i,"site_name"),"Gamma Media")
  self.assertIsNone(a.single(read(URLS[2])["source_identity065"],"canonical"))
  self.assertIsNone(a.single(a.normalized({"canonical":{"values":["https://example.com/login"],"invalid":False}},URLS[0]),"canonical"))
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    first=state.action("chat_send",{"text":Q});self.assertEqual(state.chat.last_anchor()["sources"],SELECTED)
    self.assertIn("Wspólne deklaracje pochodzenia: 1; zachowane rezerwowo: 1.",first["answer"])
    for i,u in enumerate(SELECTED,1):self.assertIn(f"[S{i}] {u}",first["answer"])
    result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn(SITE_EXPECTED,result["answer"])
    self.assertEqual(result["history"][-1]["sources"],SELECTED);self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,3)
    self.assertEqual([x.args[0] for x in s.call_args_list],["Silnik Delta"])
    self.assertEqual([x.args[0] for x in r.call_args_list],URLS);self.assertNotIn(CANON,[x.args[0] for x in r.call_args_list])
    for i,u in enumerate(SELECTED,1):self.assertIn(f"[S{i}] {u}",result["answer"])
   mem.db.close()
 def test_order_and_preview_after_related_reserve(self):
  import research,research_audit059 as audit
  for provider_urls,selected in ((URLS,SELECTED),(URLS[:2],URLS[:2])):
   events=[];reads=[]
   def reader(u):reads.append(u);return read(u)
   def provider(q):
    data=search(q);data["links"]=[r for r in data["links"] if r["url"] in provider_urls];return data
   answer,links,rows=research.run(Q,"Silnik Delta",search=provider,reader=reader,preview=events.append,prefer_full=True)
   self.assertEqual(reads,provider_urls);self.assertEqual(links,selected)
   self.assertEqual([r["url"] for r in rows],selected)
   self.assertEqual([e["url"] for e in events],provider_urls)
   self.assertIn("źródło [S1]",events[0]["text"])
   self.assertIn("wspólna deklaracja pochodzenia, kandydat rezerwowy (bez numeru źródła)",events[1]["text"])
   self.assertNotIn("[S",events[1]["text"])
   if len(provider_urls)==3:self.assertIn("źródło [S2]",events[2]["text"])
   for i,r in enumerate(rows,1):
    self.assertIn(f"[S{i}] {r['url']}",answer)
    self.assertTrue(audit.quoted(r))
    for quote in audit.quoted(r):self.assertIn(quote,answer)
   report=a.answer({"kind":"research","sources":links,"read_sources":rows})
   pair="[S1], [S3]" if len(links)==3 else "[S1], [S2]"
   self.assertIn("Wspólny deklarowany adres kanoniczny: "+pair,report)
   self.assertIn("Wspólna deklarowana nazwa witryny: "+pair,report)
   self.assertNotIn(CANON,reads)
