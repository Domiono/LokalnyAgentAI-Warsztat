import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Memory,Workspace
from gui import State
from negative_lesson_fixture065 import *
import negative_lesson065 as n
class Negative(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup)
  self.root=Path(td.name);self.code=self.root/"cost.py";self.code.write_bytes(OLD)
  self.csv=self.root/"Tests.csv";self.csv.write_bytes(FAIL_CSV)
  home=patch.object(Path,"home",return_value=self.root);home.start();self.addCleanup(home.stop)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.state=State(self.w,self.db,object())
  self.send=lambda message:self.state.chat.send(message)["answer"]
 def prepare(self):
  self.assertIn("Zapamiętałem testy",self.send(SAVE));self.assertIn("po zmianie 3/3",self.send(REPAIR))
  self.assertEqual(len(self.w.pending),1)
 def test_record_and_no_repeat_after_restart(self):
  self.prepare();self.assertIn("regresje 2",self.send(REJECT));self.assertFalse(self.w.pending)
  record=n.stored(self.state.chat);self.assertNotIn("def fee",record);self.assertNotIn("cost.py",record);self.assertNotIn("2;4;13",record)
  self.state=State(self.w,self.db,object())
  self.assertEqual(self.send(REPAIR),n.BLOCK);self.assertFalse(self.w.pending)
  self.assertEqual(self.code.read_bytes(),OLD);self.assertEqual(self.csv.read_bytes(),FAIL_CSV)
 def test_changed_csv_allows_candidate(self):
  self.prepare();self.send(REJECT);self.csv.write_bytes(PASS_CSV)
  self.assertIn("po zmianie 3/3",self.send(REPAIR))
  self.assertEqual(len(self.w.pending),1)
  self.assertIn("Nie zapisałem odrzucenia",self.send(REJECT));self.assertEqual(len(self.w.pending),1)
  self.assertIn("regresje 0",self.send(REJECT))
 def test_no_explicit_reject_no_record_and_invalid(self):
  self.prepare();self.csv.write_bytes(b"broken")
  self.assertEqual(self.send(REJECT),n.BAD);self.assertEqual(n.stored(self.state.chat),"{}")
  self.assertEqual(len(self.w.pending),1)
 def test_clear_and_scope(self):
  self.prepare();self.send(REJECT)
  other=self.root/"other";other.mkdir();(other/"cost.py").write_bytes(OLD);(other/"Tests.csv").write_bytes(FAIL_CSV)
  s=State(Workspace(other),self.db,object());s.chat.send(SAVE)
  self.assertIn("po zmianie 3/3",s.chat.send(REPAIR)["answer"])
  self.assertIn("Usunąłem pamięć",self.send(CLEAR));self.assertIn("po zmianie 3/3",self.send(REPAIR))
 def test_other_file_examples_not_invalidate(self):
  self.prepare();self.send(REJECT)
  (self.root/"independent.py").write_bytes(OLD)
  self.assertIn("Zapamiętałem testy",self.send(SAVE.replace("cost.py","independent.py")))
  self.assertEqual(self.send(REPAIR),n.BLOCK)
 def test_expanded_same_file_tests_allow_reconsideration(self):
  self.prepare();self.send(REJECT)
  self.assertIn("Zapamiętałem testy",self.send("Zapisz testy w cost.py dla 1 i 1 wynik 8"))
  self.assertIn("po zmianie 4/4",self.send(REPAIR))
  self.assertEqual(len(self.w.pending),1)
 def test_removed_csv_does_not_repeat_unknown_evidence(self):
  self.prepare();self.send(REJECT);self.csv.unlink()
  self.assertEqual(self.send(REPAIR),n.UNAVAILABLE);self.assertFalse(self.w.pending)
  self.assertIn("Usunąłem pamięć",self.send(CLEAR));self.assertIn("po zmianie 3/3",self.send(REPAIR))
