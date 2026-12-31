import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,symptom_repair066 as m
from symptom_repair_fixture066 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
  for q in (SAVE1,SAVE2):self.state.action("chat_send",{"text":q})
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def test_actual_natural_and_review(self):
  answer=self.state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("Powiązany plik: Camera.py",answer);self.assertIn("po propozycji 3/3",answer)
  self.assertEqual((self.root/"Camera.py").read_bytes(),FILES["Camera.py"])
  p=next(iter(self.state.w.pending))
  saved=self.state.action("apply",{"id":p})["answer"]
  self.assertIn("Zapisano Camera.py",saved);self.assertEqual((self.root/"Camera.py").read_bytes(),EXPECTED)
  self.assertEqual((self.root/"Audio.py").read_bytes(),FILES["Audio.py"])
 def test_stale_other_evidence_held(self):
  self.state.action("chat_send",{"text":TASK});p=next(iter(self.state.w.pending))
  (self.root/"Screen.py").write_text("pass")
  with self.assertRaisesRegex(ValueError,"dowody"):self.state.action("apply",{"id":p})
  self.assertEqual((self.root/"Camera.py").read_bytes(),FILES["Camera.py"])
 def test_ambiguity_held(self):
  (self.root/"Backup.py").write_bytes(FILES["Audio.py"].replace(b"audio_mix",b"camera_mix"))
  self.state.action("chat_send",{"text":SAVE2.replace("Audio.py","Backup.py")})
  ans=self.state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn(m.AMBIG,ans);self.assertFalse(self.state.w.pending)
 def test_vary_symptom_audio(self):
  ans=self.state.action("chat_send",{"text":"Dźwięk nie działa, zaradź temu"})["answer"]
  self.assertIn("Powiązany plik: Audio.py",ans);self.assertEqual(next(iter(self.state.w.pending.values()))["path"],"Audio.py")
 def test_no_test_evidence_keeps_route(self):
  ans=self.state.action("chat_send",{"text":"Postać nie reaguje na kolizje, popraw to"})["answer"]
  self.assertFalse(self.state.w.pending);self.assertIn("bez modelu",ans)
 def test_colloquial_price(self):
  (self.root/"Price.py").write_bytes(b"def checkout_price(x,y):\n    return x + y + 7\n")
  self.state.action("chat_send",{"text":SAVE1.replace("Camera.py","Price.py")})
  ans=self.state.action("chat_send",{"text":"Koszyk zaniża mi cenę, ogarnij to"})["answer"]
  self.assertIn("Powiązany plik: Price.py",ans)
 def test_comment_filename_decoy_does_not_match(self):
  (self.root/"CameraDecoy.py").write_bytes(b"# camera speed jitter\ndef mean(a,b):\n return a + b / 2\n")
  self.state.action("chat_send",{"text":SAVE2.replace("Audio.py","CameraDecoy.py")})
  ans=self.state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("Powiązany plik: Camera.py",ans)
 def test_test_data_change_holds(self):
  self.state.action("chat_send",{"text":TASK});pid=next(iter(self.state.w.pending))
  self.mem.db.execute("UPDATE chat_options SET value='{}' WHERE name='saved_math_cases059'")
  with self.assertRaisesRegex(ValueError,"dowody"):self.state.action("apply",{"id":pid})
  self.assertEqual((self.root/"Camera.py").read_bytes(),FILES["Camera.py"])
 def test_actual_rejected_evidence_not_repeated(self):
  from negative_lesson_fixture065 import FAIL_CSV,REJECT
  (self.root/"Tests.csv").write_bytes(FAIL_CSV)
  self.state.action("chat_send",{"text":TASK})
  rejected=self.state.action("chat_send",{"text":REJECT})["answer"]
  self.assertIn("regresje 2",rejected);self.assertFalse(self.state.w.pending)
  got=self.state.action("chat_send",{"text":TASK})["answer"]
  self.assertIn("Nie powtarzam propozycji",got);self.assertFalse(self.state.w.pending)
 def test_stage_validation_error_does_not_fall_through(self):
  from unittest.mock import patch
  with patch.object(self.state.w,"propose",side_effect=ValueError("validation")):
   got=self.state.action("chat_send",{"text":TASK})["answer"]
   self.assertIn("Nie przygotowałem zweryfikowanej poprawki",got)
  self.assertFalse(self.state.w.pending)
