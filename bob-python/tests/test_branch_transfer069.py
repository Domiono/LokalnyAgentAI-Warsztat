from pathlib import Path
import tempfile,unittest
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from branch_transfer_fixture069 import *
import repair_transfer067 as t
class BranchTransfer(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  (self.p/"cost.py").write_bytes(OLD);(self.p/"total.py").write_bytes(DEST)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def apply(self):self.s.action("apply",{"id":next(iter(self.w.pending))})
 def learn(self):
  self.assertIn("Zaliczone 2/3",self.chat(SAVE));self.assertIn("po zmianie 3/3",self.chat(REPAIR));self.apply()
  self.assertIn("ponownie zaliczyła 3/3",self.chat(LEARN));self.assertEqual((self.p/"cost.py").read_bytes(),FIXED)
 def test_actual_parameter_renaming_and_independent_tests(self):
  self.learn();self.chat(SAME_TEST);self.assertEqual(self.chat(TRANSFER),t.BAD);self.assertFalse(self.w.pending)
  self.chat("Usun zapisane testy w total.py");self.assertIn("Zaliczone 2/3",self.chat(DEST_TEST));self.s=State(self.w,self.db,object())
  result=self.chat(TRANSFER);self.assertIn("zmianę warunku > → >=",result);self.assertIn("przed 2/3, po 3/3",result)
  self.assertEqual((self.p/"total.py").read_bytes(),DEST)
  self.apply();self.assertEqual((self.p/"total.py").read_bytes(),DEST_FIXED)
 def test_gdscript_independent_heldout_guard_changes(self):
  for initial,fixed,source_expected,target_expected in [
   ("<","<=", (15,9,12), (17,7,13)),
   ("==","!=", (4,20,12), (6,18,13)),
  ]:
   with self.subTest(initial):
    a=("extends RefCounted\nfunc cost(x: int,y: int) -> int:\n  if x "+initial+" y:\n    return x + 10\n  return x - 1\n").encode()
    b=("extends RefCounted\nfunc reward(a: int,b: int) -> int:\n  if a "+initial+" b:\n    return a + 10\n  return a - 1\n").encode()
    # Independent synthetic examples cover <, = and > for both original and target.
    src=[(5,5),(10,2),(2,6)];dst=[(7,7),(8,1),(3,9)]
    sp="cost_"+("less" if initial=="<" else "eq")+".gd";tp="total_"+("less" if initial=="<" else "eq")+".gd"
    (self.p/sp).write_bytes(a);(self.p/tp).write_bytes(b)
    def save(path,rows,expected):return "Zapisz testy w "+path+" dla "+" oraz ".join(f"{x} i {y} wynik {v}" for (x,y),v in zip(rows,expected))
    self.chat(save(sp,src,source_expected))
    self.assertIn("po zmianie 3/3",self.chat("Napraw wzor w "+sp+" wedlug zapisanych testow"))
    self.apply();self.assertEqual((self.p/sp).read_bytes(),a.replace(initial.encode()+b" y",fixed.encode()+b" y"))
    self.assertIn("ponownie zaliczyła 3/3",self.chat(LEARN))
    self.chat(save(tp,dst,target_expected))
    result=self.chat("Przenies sprawdzona naprawe wzoru z "+sp+" do "+tp)
    self.assertIn("zmianę warunku "+initial+" → "+fixed,result)
    self.assertEqual((self.p/tp).read_bytes(),b);self.apply()
    self.assertEqual((self.p/tp).read_bytes(),b.replace(initial.encode()+b" b",fixed.encode()+b" b"))
 def test_late_stale_and_wrong_shape(self):
  self.learn();self.chat(DEST_TEST)
  (self.p/"total.py").write_bytes(DEST.replace(b"a - 1",b"a - 2"));self.assertEqual(self.chat(TRANSFER),t.BAD)
  (self.p/"total.py").write_bytes(DEST);self.assertIn("po 3/3",self.chat(TRANSFER))
  before=self.s.undo.db.execute("SELECT * FROM last_local_edit").fetchone()
  real=tempfile.NamedTemporaryFile
  def changed(*a,**kw):
   h=real(*a,**kw);(self.p/"cost.py").write_bytes(FIXED+b"# changed late\r\n");return h
  with patch("agent.tempfile.NamedTemporaryFile",side_effect=changed):
   with self.assertRaises(ValueError):self.apply()
  self.assertEqual((self.p/"total.py").read_bytes(),DEST);self.assertEqual(self.s.undo.db.execute("SELECT * FROM last_local_edit").fetchone(),before)
