import tempfile,unittest
from unittest.mock import patch
import gui,public_web,research_source052
from agent import Workspace,Memory
class Model:
 def complete(self,messages,tools):raise AssertionError("model not needed")
class NumberedSourceTests(unittest.TestCase):
 def test_source_exact_and_no_new_fetch(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,Model())
   a="https://example.org/a";b="https://example.net/b"
   pages={a:b"<title>Solar</title><p>Solar alpha produces green light and has a test value.</p>",b:b"<title>Solar B</title><p>Solar beta uses a separate storage battery in this synthetic fixture.</p>"}
   with patch("research.web_search.search",return_value={"provider":"fixtures","links":[{"url":a},{"url":b}]}),patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(pages[u],u)) as read:
    x=s.action("chat_send",{"text":"Co to jest solar?"});self.assertEqual(x["history"][-1]["sources"],[a,b]);self.assertEqual(read.call_count,2)
   with patch.object(public_web,"read_url",side_effect=AssertionError("network")),patch.object(s.agent.model,"complete",side_effect=AssertionError("model")):
    x=s.action("chat_send",{"text":"Pokaż odczyt źródła S2"})["answer"];self.assertIn("Solar beta",x);self.assertNotIn("Solar alpha",x);self.assertIn(b,x)
    x=s.action("chat_send",{"text":"Znajdź w źródle S1 green"})["answer"];self.assertIn("Solar alpha",x);self.assertNotIn("Solar beta",x)
    self.assertIn("Nie ma takiego",s.action("chat_send",{"text":"Pokaż odczyt źródła S9"})["answer"])
    self.assertIn("Solar beta",s.action("chat_send",{"text":"Pokaż fragmenty źródła 2"})["answer"])
   mem.db.close()
 def test_bad_anchor_and_links(self):
  self.assertIsNone(research_source052.request("pokaż źródło dokumentu"))
  a={"kind":"research","sources":["https://example.net/"],"read_sources":[{"kind":"web","url":"https://example.org/","excerpts":["not a match"]}]}
  self.assertIn("Nie potwierdzono",research_source052.result(a,1,""))
  self.assertIn("Najpierw",research_source052.result(None,1,""))
