import tempfile,unittest,copy
from unittest.mock import patch
from agent import Workspace,Memory
import gui,web_search,public_web,research_report068 as m
from research_report_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Report068(unittest.TestCase):
 def test_state_evidence_file_payload_and_old_list(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});a=s.chat.last_anchor();self.assertEqual(a["sources"],URLS)
    two=s.action("chat_send",{"text":REPORT});r=two["history"][-1]["research_report"]
    self.assertIn(LABEL,r);self.assertEqual(s.chat.last_anchor()["read_sources"],a["read_sources"])
    for i,u in enumerate(URLS,1):self.assertIn(f"[S{i}] {u}",r);self.assertIn(DATES[i-1]+" (deklaracja strony)",r)
    for v in INTRO+NUM:self.assertIn(v,r)
    self.assertIn("Pominięto cytat mogący zawierać dane wrażliwe",r)
    self.assertNotIn("test@example.org",r);self.assertNotIn("UNVERIFIED",r);self.assertNotIn("99 kg",r);self.assertIn("stan",r)
    three=s.action("chat_send",{"text":LIST});r=three["history"][-1]["research_report"];self.assertNotIn(INTRO[0],r);self.assertNotIn(NUM[0],r);self.assertNotIn("test@example.org",r);self.assertIn("Liczba potwierdzonych odczytów: 3",r)
    self.assertEqual(get.call_count,1);self.assertEqual(rd.call_count,3)
   mem.db.close()
 def test_never_metadata_or_tampered_citation(self):
  row={"kind":"web","url":URLS[0],"excerpts":[INTRO[0]],"citation_indexes":[0]}
  a={"kind":"research","research_query":QUERY,"sources":[URLS[0]],"read_sources":[row],"interrupted_public068":True}
  self.assertIn("Odczyt był przerwany",m.report(a))
  bad=copy.deepcopy(a);bad["read_sources"][0]["citation_indexes"]=[9];self.assertIsNone(m.report(bad))
  self.assertFalse(m.safe("Kontakt 123 456 789"));self.assertFalse(m.safe("email test@example.org"))
