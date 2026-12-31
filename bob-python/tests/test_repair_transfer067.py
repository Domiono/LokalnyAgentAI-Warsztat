from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from repair_transfer_fixture067 import *
import repair_transfer067 as t,repair_lesson065 as lesson
class TransferRepair(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  (self.p/"cost.py").write_bytes(OLD);(self.p/"total.py").write_bytes(DEST)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def apply(self):self.s.action("apply",{"id":next(iter(self.w.pending))})
 def learn(self):
  self.chat(SAVE);self.assertIn("po zmianie 3/3",self.chat(REPAIR));self.apply()
  self.assertIn("ponownie zaliczyła 3/3",self.chat(LEARN));self.assertEqual((self.p/"cost.py").read_bytes(),FIXED)
 def test_actual_parameter_renaming_independent_tests_and_review(self):
  self.learn();self.chat(DEST_TEST);self.s=State(self.w,self.db,object())
  result=self.chat(TRANSFER);self.assertIn("zmianę operatora + → *",result);self.assertIn("przed 0/3, po 3/3",result)
  self.assertEqual((self.p/"total.py").read_bytes(),DEST)
  pending=next(iter(self.w.pending.values()));self.assertEqual(pending["repair_transfer067"],"cost.py")
  self.apply();self.assertEqual((self.p/"total.py").read_bytes(),DEST_FIXED)
  self.assertEqual((self.p/"cost.py").read_bytes(),FIXED)
 def test_gdscript_same_primitive_types_and_new_inputs(self):
  a="extends RefCounted\nfunc fee(x: int,y: int) -> int:\n    return x + y + 7\n"
  b="extends RefCounted\nfunc total(a: int,b: int) -> int:\n    return a + b + 7\n"
  (self.p/"cost.gd").write_text(a);(self.p/"total.gd").write_text(b)
  self.chat(SAVE.replace(".py",".gd"));self.assertIn("po zmianie 3/3",self.chat(REPAIR.replace(".py",".gd")));self.apply()
  self.assertIn("ponownie zaliczyła 3/3",self.chat(LEARN))
  self.chat(DEST_TEST.replace(".py",".gd"));self.assertIn("po 3/3",self.chat(TRANSFER.replace(".py",".gd")))
  self.assertEqual((self.p/"total.gd").read_text(),b);self.apply()
  self.assertEqual((self.p/"total.gd").read_text(),b.replace("a + b","a * b"))
 def test_missing_source_and_independent_tests_required(self):
  self.chat(DEST_TEST);self.assertEqual(self.chat(TRANSFER),t.BAD)
  self.learn();self.chat("Usun zapisane testy w total.py");self.chat(SAME_TEST);self.assertEqual(self.chat(TRANSFER),t.BAD)
  self.assertFalse(self.w.pending)
 def test_mismatch_and_changed_source_after_staging_block(self):
  self.learn()
  (self.p/"total.py").write_bytes(DEST.replace(b" + 7",b" + 8"));self.chat(DEST_TEST);self.assertEqual(self.chat(TRANSFER),t.BAD)
  (self.p/"total.py").write_bytes(DEST);self.chat(DEST_TEST);self.assertIn("po 3/3",self.chat(TRANSFER))
  (self.p/"cost.py").write_bytes(FIXED.replace(b" + 7",b" + 8"))
  with self.assertRaisesRegex(ValueError,"Zmieniono testy"):self.apply()
  self.assertEqual((self.p/"total.py").read_bytes(),DEST)
 def test_withdrawn_lesson_and_project_scope(self):
  self.learn();self.chat(DEST_TEST);self.assertIn("po 3/3",self.chat(TRANSFER))
  self.chat(DROP)
  with self.assertRaisesRegex(ValueError,"Zmieniono testy"):self.apply()
  self.assertEqual((self.p/"total.py").read_bytes(),DEST)
  other=self.p/"other";other.mkdir();(other/"cost.py").write_bytes(FIXED);(other/"total.py").write_bytes(DEST)
  self.s=State(Workspace(other),self.db,object());self.assertEqual(self.chat(TRANSFER),t.BAD)
 def test_late_stale_preserves_previous_verified_undo(self):
  self.learn();before=self.s.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  self.chat(DEST_TEST);self.assertIn("po 3/3",self.chat(TRANSFER))
  for changed_source in (True,False):
   real=tempfile.NamedTemporaryFile;injected=[]
   def changed(*a,**kw):
    h=real(*a,**kw)
    f=self.p/("cost.py" if changed_source else "total.py")
    f.write_bytes((FIXED if changed_source else DEST)+b"# changed late\n");injected.append(True)
    return h
   with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
    with self.assertRaises(ValueError):self.apply()
   self.assertEqual(injected,[True]);self.assertEqual(self.s.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
   self.assertEqual((self.p/"total.py").read_bytes(),DEST if changed_source else DEST+b"# changed late\n")
   (self.p/"cost.py").write_bytes(FIXED);(self.p/"total.py").write_bytes(DEST)
