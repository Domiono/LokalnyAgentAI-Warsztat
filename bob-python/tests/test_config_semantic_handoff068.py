"""Actual State overlap: file-family inference must not hide a proven local config fault."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,config_key_goal068 as cfg
from config_key_fixture068 import AUDIO
from measurement_follow_fixture067 import FILES
REPAIR="Dźwięk nie działa w tym projekcie, popraw to"
READ="Dźwięk nie działa w tym projekcie, tylko sprawdź"
class Handoff(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
  for n,b in AUDIO.items():(self.root/n).write_bytes(b)
 def tearDown(self):
  self.mem.db.close();self.t.cleanup()
 def send(self,q):
  a=self.state.action("chat_send",{"text":q})["answer"]
  turns=self.state.chat.history()[-2:]
  self.assertEqual([(t["role"],t["content"]) for t in turns],[("user",q),("assistant",a)])
  return a
 def unchanged(self):
  for n,b in AUDIO.items():self.assertEqual((self.root/n).read_bytes(),b)
 def test_readonly_and_explicit_repair(self):
  a=self.send(READ);self.assertIn("audio_loader.py:4",a);self.assertIn("tylko sprawdziłem",a);self.assertFalse(self.state.w.pending);self.unchanged()
  a=self.send(REPAIR);self.assertIn("zero braków",a);self.assertIn("voluem → volume",a);self.assertEqual(len(self.state.w.pending),1);self.unchanged()
  self.state.action("apply",{"id":next(iter(self.state.w.pending))})
  self.assertEqual((self.root/"audio.json").read_bytes(),AUDIO["audio.json"].replace(b'"voluem"',b'"volume"'))
 def test_real_asset_preserves_media_semantics(self):
  (self.root/"Audio.wav").write_bytes(FILES["Dzwiek.wav"])
  with patch.object(cfg,"scan",side_effect=AssertionError("no source scan")):
   a=self.send(READ);self.assertIn("1/1 ma odczyt",a);self.assertIn("Audio.wav",a)
   a=self.send(REPAIR);self.assertIn("Nie rozpocząłem planu",a)
  self.assertFalse(self.state.w.pending);self.unchanged()
  self.assertEqual((self.root/"Audio.wav").read_bytes(),FILES["Dzwiek.wav"])
 def test_mixed_write_export_and_non_fault_hold(self):
  with patch.object(cfg,"scan",side_effect=AssertionError("no source scan")):
   for q in ("Sprawdź dźwięk w tym projekcie i napraw",REPAIR+" i wyślij na GitHub",REPAIR+" i zmniejsz obraz",REPAIR+" i wytnij",REPAIR+" i usuń plik"):
    self.assertIn("Nie rozpocząłem planu",self.send(q),q)
  self.assertFalse(self.state.w.pending);self.unchanged()
 def test_no_proven_candidate_keeps_original_semantic_path(self):
  (self.root/"audio.json").write_bytes(AUDIO["audio.json"].replace(b'"voluem"',b'"volume"'))
  self.assertIn("Nie znalazłem dostępnych plików",self.send(READ))
  self.assertIn("Nie rozpocząłem planu",self.send(REPAIR));self.assertFalse(self.state.w.pending)
 def test_asset_added_before_approval_holds(self):
  self.assertIn("voluem → volume",self.send(REPAIR));k=next(iter(self.state.w.pending))
  (self.root/"Audio.mp3").write_bytes(b"unsupported audio placeholder")
  with self.assertRaises(ValueError):self.state.action("apply",{"id":k})
  self.unchanged()
if __name__=="__main__":unittest.main()
