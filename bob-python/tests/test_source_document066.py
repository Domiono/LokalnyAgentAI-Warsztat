import unittest,tempfile
from unittest.mock import patch
from source_document_fixture066 import *
import web_search,source_document066
class Document066(unittest.TestCase):
 def test_state_source_document_and_offline_lines(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertEqual(result["history"][-1]["sources"],[URL])
    result=state.action("chat_send",{"text":PDF});self.assertIn("Nie mam bezpiecznego odczytu tekstu PDF",result["answer"]);self.assertEqual(r.call_count,1)
    result=state.action("chat_send",{"text":DOC});self.assertIn(EXPECTED,result["answer"]);self.assertIn('[wiersz 3] „Napięcie znamionowe',result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    result=state.action("chat_send",{"text":FOLLOW});self.assertIn("[wiersz 3]",result["answer"]);self.assertNotIn("[wiersz 1]",result["answer"]);self.assertIn("Nie pobierałem dokumentu ponownie",result["answer"]);self.assertEqual([x.args[0] for x in r.call_args_list],READS);self.assertEqual(s.call_count,1)
   mem.db.close()
 def test_bad_mime_and_invalid_scope(self):
  anchor={"kind":"research","sources":[URL],"read_sources":[{"kind":"web","url":URL,"excerpts":["evidence"],"links":[{"url":TXT,"label":"Instrukcja TXT"},{"url":"https://example.org/secret.txt","label":"Zdalny"}]}]}
  spec=source_document066.request(DOC)
  with patch.object(public_web,"read_url",return_value=public_web.extract(b"<p>Fake text from a different format.</p>",TXT)) as r:
   answer,kept=source_document066.run(anchor,spec);self.assertIn("Nie potwierdziłem odczytu",answer);self.assertIs(kept,anchor)
   answer,_=source_document066.run(anchor,(1,"Zdalny"));self.assertEqual(r.call_count,1)
 def test_bounded_line_positions(self):
  cap=source_document066.capture("first\n\n"+("x"*351)+"\nlast\n"+"\n".join("line "+str(i) for i in range(80)))
  self.assertEqual(cap["lines"][:2],[[1,"first"],[4,"last"]]);self.assertEqual(len(cap["lines"]),64);self.assertTrue(cap["limited"])
