import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,public_web,research_compare053 as c,web_search
class NoModel:
 def complete(self,*a):raise AssertionError("no inference")
class TestCompare(unittest.TestCase):
 def test_missing_and_mismatch(self):
  self.assertIsNone(c.request("porównaj pliki a.py i b.py"))
  self.assertIn("Najpierw",c.result(None,"tekstura"))
  a={"kind":"research","sources":["https://example.net/a"],"read_sources":[{"kind":"web","url":"https://example.org/a","excerpts":["tekstura"]}]}
  self.assertIn("Nie ma potwierdzonych",c.result(a,"tekstura"))
 def test_source_gaps_preserve_numbers_and_no_match(self):
  a={"kind":"research","sources":["https://example.org/a","https://example.net/b","https://example.com/c"],"read_sources":[{"kind":"web","url":"https://invalid.org/a","excerpts":["chemiczna"]},{"kind":"web","url":"https://example.net/b","excerpts":["energia chemiczna","energia swiatla","chemiczna"]},{"kind":"web","url":"https://example.com/c","excerpts":["energia","chemiczna"]}]}
  r=c.result(a,"energia chemiczna");self.assertNotIn("[S1]",r);self.assertIn("[S2]",r);self.assertIn("[S3]",r);self.assertIn("„energia chemiczna”",r);self.assertNotIn("„energia swiatla”",r);self.assertIn("Brak fragmentu zawierającego wszystkie hasła",r)
 def test_chat_two_reads_and_followup(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   urls=["https://example.org/a","https://example.net/b"]
   fixtures={urls[0]:b"<title>Fotosynteza A</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",urls[1]:b"<title>Fotosynteza B</title><p>Fotosynteza wykorzystuje swiatlo sloneczne w procesie biologicznym.</p>"}
   with patch.object(web_search,"search",return_value={"provider":"fixture","links":[{"url":u} for u in urls]}),patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(fixtures[u],u)):
    s.action("chat_send",{"text":"Co to jest fotosynteza?"})
   with patch.object(public_web,"read_url",side_effect=AssertionError("network")),patch.object(web_search,"search",side_effect=AssertionError("search")):
    out=s.action("chat_send",{"text":"Porównaj źródła pod kątem chemiczna"})["answer"]
    self.assertIn("[S1]",out);self.assertIn("chemiczna.",out);self.assertIn("[S2]",out);self.assertIn("Brak fragmentu",out);self.assertNotIn("wykorzystuje swiatlo",out)
    next=s.action("chat_send",{"text":"Pokaż odczyt źródła S2"})["answer"]
    self.assertIn("wykorzystuje swiatlo",next)
   mem.db.close()
if __name__=="__main__":unittest.main()
