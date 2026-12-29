import os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from undo050 import requested

class UndoLastEdit(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.base=Path(self.tmp.name);self.root=self.base/"project";self.root.mkdir()
  self.p=self.root/"script.py";self.original=b"def enabled(value):\r\n    return bool(value)\r\n"
  self.p.write_bytes(self.original);self.db=self.base/"private.db";self.m=Memory(self.db);self.s=State(Workspace(self.root),self.m,PhotoOnlyModel())
 def tearDown(self):
  self.m.db.close();self.tmp.cleanup()
 def save(self):
  k=self.s.w.propose("script.py","def enabled(value):\n    return value == 'true'\n")["proposal"]
  self.s.action("apply",{"id":k});self.new=self.p.read_bytes()
 def request(self):
  return self.s.action("chat_send",{"text":"Cofnij ostatnią poprawkę."})
 def test_restart_preview_cancel_then_restore_exact_crlf(self):
  self.save();self.m.db.close();self.m=Memory(self.db);self.s=State(Workspace(self.root),self.m,PhotoOnlyModel())
  r=self.request();self.assertIn("Przygotowałem cofnięcie",r["answer"]);self.assertEqual(self.p.read_bytes(),self.new)
  key=r["proposals"][0]["id"];self.assertTrue(r["proposals"][0]["undo"])
  self.s.action("discard",{"id":key});self.assertEqual(self.p.read_bytes(),self.new)
  r=self.request();result=self.s.action("apply",{"id":r["proposals"][0]["id"]})
  self.assertIn("Cofnięto poprawkę",result["answer"]);self.assertEqual(self.p.read_bytes(),self.original)
  self.assertIn("Nie cofnąłem",self.request()["answer"])
 def test_outside_edit_before_and_after_preview(self):
  self.save();self.p.write_text("external")
  self.assertIn("Nie nadpiszę",self.request()["answer"]);self.p.write_bytes(self.new)
  key=self.request()["proposals"][0]["id"];self.p.write_text("another editor")
  with self.assertRaisesRegex(ValueError,"Nie nadpiszę"):self.s.action("apply",{"id":key})
  self.assertEqual(self.p.read_text(),"another editor")
 def test_moved_target_same_bytes_and_other_project(self):
  self.save();other=self.root/"renamed.py";self.p.rename(other);self.p.write_bytes(self.new)
  self.assertIn("Nie nadpiszę",self.request()["answer"])
  foreign=self.base/"another";foreign.mkdir();(foreign/"script.py").write_bytes(self.new)
  s=State(Workspace(foreign),self.m,PhotoOnlyModel())
  r=s.action("chat_send",{"text":"Cofnij ostatnią zmianę"});self.assertIn("innego projektu",r["answer"]);self.assertFalse(r["proposals"])
 def test_new_file_not_deleted_or_older_undo(self):
  self.save();k=self.s.w.propose("new.txt","new")["proposal"];self.s.action("apply",{"id":k})
  self.assertIn("Nie ma potwierdzonej",self.request()["answer"]);self.assertEqual((self.root/"new.txt").read_text(),"new")
 def test_failed_write_preserves_private_original_not_eligible_for_undo(self):
  k=self.s.w.propose("script.py","print(1)\n")["proposal"]
  with patch("agent.os.replace",side_effect=OSError("I/O")):
   with self.assertRaises(OSError):self.s.action("apply",{"id":k})
  self.assertEqual(self.p.read_bytes(),self.original)
  self.assertEqual(self.m.db.execute("SELECT original,state FROM last_local_edit").fetchone(),(self.original,"prepared"))
 def test_undo_readback_mismatch_is_not_success(self):
  self.save();key=self.request()["proposals"][0]["id"];real=os.replace
  def changed(a,b):
   real(a,b);Path(b).write_text("outside")
  with patch("undo050.os.replace",side_effect=changed):
   with self.assertRaisesRegex(ValueError,"Nie potwierdzono cofnięcia"):self.s.action("apply",{"id":key})
  self.assertEqual(self.p.read_text(),"outside");self.assertIn(key,self.s.w.pending)
  self.assertEqual(self.m.db.execute("SELECT original FROM last_local_edit").fetchone()[0],self.original)
 def test_undo_can_restore_syntactically_invalid_original(self):
  self.original=b"def broken(\n";self.p.write_bytes(self.original)
  k=self.s.w.propose("script.py","print(1)\n")["proposal"];self.s.action("apply",{"id":k})
  key=self.request()["proposals"][0]["id"];self.s.action("apply",{"id":key});self.assertEqual(self.p.read_bytes(),self.original)
 def test_intent(self):
  for x in ["Cofnij ostatnią poprawkę", "Proszę wycofaj zmianę."]:self.assertTrue(requested(x))
  for x in ["napisz poradnik jak cofnąć ostatnią poprawkę", "cofnij przelew", "cofnij zmianę w systemie"]:self.assertFalse(requested(x))
