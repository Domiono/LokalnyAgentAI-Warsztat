import tempfile,unittest
from unittest.mock import patch
from html_document_fixture068 import *
import web_search,html_document068 as h
class HtmlDocument068(unittest.TestCase):
 def test_state_public_link_read_then_local_condition(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    s.action("chat_send",{"text":Q});p=s.action("chat_send",{"text":PDF});self.assertIn("Nie mam bezpiecznego odczytu tekstu PDF",p["answer"])
    one=s.action("chat_send",{"text":DOC});self.assertIn(BODY,one["answer"]);self.assertIn(SECOND,one["answer"]);self.assertNotIn("99 V",one["answer"])
    two=s.action("chat_send",{"text":FOLLOW});self.assertIn("[sekcja: Warunki montażu]",two["answer"]);self.assertIn(BODY,two["answer"]);self.assertNotIn(SECOND,two["answer"]);self.assertIn(DOC_URL,two["answer"]);self.assertIn("Nie pobierałem dokumentu ponownie",two["answer"])
    three=s.action("chat_send",{"text":MISS});self.assertIn("Nie potwierdziłem pasującego fragmentu",three["answer"])
    self.assertEqual([x.args[0] for x in get.call_args_list],[QUERY]);self.assertEqual([x.args[0] for x in rd.call_args_list],[URL,DOC_URL])
   mem.db.close()
 def test_bad_or_missing_actual_body_held(self):
  r=public_web.extract(DOCUMENT.encode(),DOC_URL)
  self.assertIsNotNone(h.capture(r));r["evidence"]=[];self.assertIsNone(h.capture(r))
  self.assertFalse(h.eligible("https://example.com/hidden.pdf"));self.assertFalse(h.eligible("https://example.com/other.txt"))
