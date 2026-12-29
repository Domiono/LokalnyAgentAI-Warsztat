import unittest,tempfile
from unittest.mock import patch
from agent import Workspace,Memory
import gui,public_web,web_search,capture_time053
class NoModel:
 def complete(self,*a):raise AssertionError
class TestCapture(unittest.TestCase):
 def test_missing_and_invalid(self):
  for row in (None,{},{"read_at_epoch_ms":"2026"},{"read_at_epoch_ms":99999999999999}):
   self.assertIn("nie został zapisany",capture_time053.label(row))
 def test_capture_time_retained(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   urls=["https://example.org/a","https://example.net/b"]
   fixtures={urls[0]:b"<title>Fotosynteza A</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",urls[1]:b"<title>Fotosynteza B</title><p>Fotosynteza wykorzystuje swiatlo sloneczne w procesie biologicznym.</p>"}
   with patch("capture_time053.time.time_ns",return_value=1767225600000000000),patch.object(web_search,"search",return_value={"provider":"fixture","links":[{"url":u} for u in urls]}),patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(fixtures[u],u)):
    s.action("chat_send",{"text":"Co to jest fotosynteza?"})
   earlier=s.chat.last_anchor()["read_sources"][1]["read_at_epoch_ms"]
   with patch("capture_time053.time.time_ns",return_value=1767225700000000000),patch.object(public_web,"read_url",side_effect=AssertionError("network")):
    out=s.action("chat_send",{"text":"Pokaż odczyt źródła S2"})["answer"];self.assertIn("2026-01-01 00:00:00 UTC",out);self.assertEqual(s.chat.last_anchor()["read_sources"][1]["read_at_epoch_ms"],earlier)
    out=s.action("chat_send",{"text":"Porównaj źródła pod kątem chemiczna"})["answer"];self.assertEqual(out.count("2026-01-01 00:00:00 UTC"),2)
   mem.db.close()
if __name__=="__main__":unittest.main()
