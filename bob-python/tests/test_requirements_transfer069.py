from pathlib import Path
import tempfile,unittest,json
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from requirements_transfer_fixture069 import *
import requirements_transfer069 as t,example_repair059 as repair
class RequirementsTransfer(unittest.TestCase):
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
 def test_actual_inherit_reproduces_target_failure(self):
  self.learn()
  self.assertIn("Nie skopiowałem",self.chat(COPY));self.assertIn("Nie przeniosłem",self.chat(TRANSFER))
  a=self.chat(INHERIT);self.assertIn("3 nowych zapisanych prób",a);self.assertIn("odziedziczonych przykładach: 0/3",a);self.assertIn("nie niezależne",a)
  self.assertFalse(self.w.pending);self.assertEqual((self.p/"total.py").read_bytes(),DEST)
  raw=repair.stored(self.s.chat);v=list(json.loads(raw).values());self.assertEqual(v[0][1],v[1][1]);self.assertEqual(v[1][2],0)
  self.s=State(self.w,self.db,object());self.assertIn("Zaliczone 0/3",self.chat(RUN))
  self.assertIn("0 nowych zapisanych prób",self.chat(INHERIT));self.assertIn("Nie przeniosłem",self.chat(TRANSFER))
 def test_conflict_stale_shape_and_missing_proof(self):
  self.assertEqual(self.chat(INHERIT),t.BAD);self.learn()
  self.chat("Zapisz testy w total.py dla 2 i 3 wynik 12");raw=repair.stored(self.s.chat)
  self.assertEqual(self.chat(INHERIT),t.BAD);self.assertEqual(raw,repair.stored(self.s.chat))
  self.chat("Usun zapisane testy w total.py");raw=repair.stored(self.s.chat)
  (self.p/"total.py").write_bytes(DEST.replace(b"+ 7",b"+ 8"));self.assertEqual(self.chat(INHERIT),t.BAD);self.assertEqual(raw,repair.stored(self.s.chat))
  (self.p/"total.py").write_bytes(DEST);(self.p/"cost.py").write_bytes(FIXED+b"# changed\n")
  self.assertEqual(self.chat(INHERIT),t.BAD);self.assertEqual(raw,repair.stored(self.s.chat))
 def test_independent_heldout_guard_reproduces_boundary_failure(self):
  from branch_transfer_fixture069 import OLD as BOLD,DEST as BDEST,SAVE as BSAVE,REPAIR as BREPAIR
  (self.p/"cost.py").write_bytes(BOLD);(self.p/"total.py").write_bytes(BDEST)
  self.chat(BSAVE);self.assertIn("po zmianie 3/3",self.chat(BREPAIR));self.apply();self.assertIn("ponownie zaliczyła 3/3",self.chat(LEARN))
  self.assertIn("odziedziczonych przykładach: 2/3",self.chat(INHERIT));self.assertIn("Zaliczone 2/3",self.chat(RUN));self.assertEqual((self.p/"total.py").read_bytes(),BDEST);self.assertFalse(self.w.pending)
