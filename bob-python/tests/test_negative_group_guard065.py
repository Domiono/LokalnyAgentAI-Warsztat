import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Memory,Workspace
from gui import State
from project_example_repair_fixture065 import *
from negative_lesson_fixture065 import FAIL_CSV,PASS_CSV,REJECT
import project_example_repair065 as group
import negative_lesson065 as n
class GroupGuard(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  p=patch.object(Path,"home",return_value=self.p);p.start();self.addCleanup(p.stop)
  for path,raw in FILES.items():(self.p/path).write_bytes(raw)
  self.csv=self.p/"Tests.csv";self.csv.write_bytes(FAIL_CSV)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.action("chat_send",{"text":q})["answer"]
  for q in (SAVE1,SAVE2):self.assertIn("Zapamiętałem testy",self.chat(q))
  self.assertIn("po zmianie 3/3",self.chat("Dopasuj wzor w Cost.py do zapisanych testow"))
  self.assertIn("regresje 2",self.chat(REJECT));self.assertFalse(self.w.pending)
 def assertNoChange(self):
  self.assertEqual({k:(self.p/k).read_bytes() for k in FILES},FILES)
 def test_entire_group_held_by_exact_failure(self):
  msg=self.chat(Q);self.assertIn(n.BLOCK,msg);self.assertIn("Cost.py",msg)
  self.assertFalse(self.w.groups);self.assertFalse(self.w.pending);self.assertNoChange()
 def test_changed_evidence_stages_then_restored_evidence_blocks_approval(self):
  self.csv.write_bytes(PASS_CSV);self.assertIn(EXPECTED,self.chat(Q));id=next(iter(self.w.groups))
  self.csv.write_bytes(FAIL_CSV)
  with self.assertRaisesRegex(ValueError,"Nie powtarzam propozycji"):self.s.action("apply",{"id":id})
  self.assertNoChange()
 def test_unavailable_holds_group(self):
  self.csv.unlink();self.assertIn(n.UNAVAILABLE,self.chat(Q));self.assertFalse(self.w.groups);self.assertNoChange()
 def test_changed_evidence_group_approval(self):
  self.csv.write_bytes(PASS_CSV);self.assertIn(EXPECTED,self.chat(Q));id=next(iter(self.w.groups))
  self.s.action("apply",{"id":id});self.assertEqual({k:(self.p/k).read_bytes() for k in FILES},REPAIRED)
