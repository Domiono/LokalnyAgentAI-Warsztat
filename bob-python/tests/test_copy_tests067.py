from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from copy_tests_fixture067 import *
import copy_tests067 as c,example_repair059 as r
class CopyTests(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  (self.p/"cost.py").write_bytes(FIXED);(self.p/"total.py").write_bytes(DEST_FIXED)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close);self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def test_copy_actual_passed_cohort_and_regression_after_restart(self):
  self.assertIn("Zaliczone 3/3",self.chat(SAVE))
  self.assertIn("3 nowych, 0",self.chat(COPY_TESTS));self.assertIn("0 nowych, 3",self.chat(COPY_TESTS))
  self.assertEqual((self.p/"cost.py").read_bytes(),FIXED);self.assertEqual((self.p/"total.py").read_bytes(),DEST_FIXED)
  self.s=State(self.w,self.db,object());self.assertIn("Zaliczone 3/3",self.chat(TEST_TARGET))
  (self.p/"total.py").write_bytes(DEST);out=self.chat(TEST_TARGET);self.assertIn("Zaliczone 0/3",out);self.assertIn("Wcześniej działały, teraz zawodzą: 3",out)
 def test_merges_compatible_existing_and_holds_conflicts(self):
  self.chat(SAVE);self.chat(DEST_TEST);self.assertIn("cel: 6/6",self.chat(COPY_TESTS))
  self.chat("Usun zapisane testy w total.py")
  self.chat("Zapamietaj testy w total.py dla 2 i 3 wynik 777")
  before=r.stored(self.s.chat);self.assertEqual(self.chat(COPY_TESTS),c.BAD);self.assertEqual(before,r.stored(self.s.chat))
 def test_source_has_to_pass_current_and_same_shape(self):
  self.chat(SAVE);before=r.stored(self.s.chat)
  (self.p/"cost.py").write_bytes(OLD);self.assertEqual(self.chat(COPY_TESTS),c.BAD)
  (self.p/"cost.py").write_bytes(FIXED);(self.p/"total.py").write_bytes(DEST_FIXED.replace(b"+ 7",b"+ 8"));self.assertEqual(self.chat(COPY_TESTS),c.BAD)
  self.assertEqual(before,r.stored(self.s.chat))
 def test_late_stale_and_cross_project(self):
  self.chat(SAVE);before=r.stored(self.s.chat);real=c.plan
  def changed(*args):
   out=real(*args);(self.p/"cost.py").write_bytes(OLD);return out
  with patch.object(c,"plan",side_effect=changed):self.assertEqual(self.chat(COPY_TESTS),c.STALE)
  self.assertEqual(before,r.stored(self.s.chat))
  other=self.p/"another";other.mkdir();(other/"cost.py").write_bytes(FIXED);(other/"total.py").write_bytes(DEST_FIXED)
  self.s=State(Workspace(other),self.db,object());self.assertEqual(self.chat(COPY_TESTS),c.BAD)
