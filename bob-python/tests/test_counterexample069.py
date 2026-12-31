import json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from counterexample_fixture069 import *
import counterexample069 as c,example_memory059 as mem,example_repair059 as repair
class Counterexample(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  (self.p/"cost.py").write_bytes(OLD)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
  self.s=State(self.w,self.db,object())
  self.chat=lambda q:self.s.chat.send(q)["answer"]
 def stage(self):
  self.assertIn("Zaliczone 0/3",self.chat(SAVE))
  self.assertIn("po zmianie 3/3",self.chat(REPAIR))
  self.assertEqual(next(iter(self.w.pending.values()))['text'].encode(),FIXED)
 def test_explicit_new_failure_invalidates_only_draft(self):
  self.stage();before=repair.stored(self.s.chat);key=next(iter(self.w.pending))
  self.assertEqual(self.chat(MATCHING),c.MATCH);self.assertEqual(before,repair.stored(self.s.chat));self.assertIn(key,self.w.pending)
  self.assertEqual(self.chat(REPEAT),c.HOLD);self.assertEqual(before,repair.stored(self.s.chat));self.assertIn(key,self.w.pending)
  result=self.chat(REJECT);self.assertIn("wcześniej 3/3, teraz 3/4",result);self.assertIn("wynik poprawki 7, oczekiwano 9",result)
  self.assertFalse(self.w.pending)
  old=next(iter(json.loads(before).values()));new=next(iter(json.loads(repair.stored(self.s.chat)).values()))
  self.assertEqual(new[1],old[1]+[['0','2','9']]);self.assertEqual((self.p/"cost.py").read_bytes(),OLD)
  a=self.chat(REPAIR);self.assertNotIn("po zmianie 4/4",a);self.assertFalse(self.w.pending)
  self.assertIsNone(self.s.chat.drafts.load())
 def test_changed_source_and_missing_pending(self):
  self.assertEqual(self.chat(REJECT),c.HOLD);self.stage()
  before=repair.stored(self.s.chat);(self.p/"cost.py").write_bytes(OLD+b"# changed\n")
  self.assertEqual(self.chat(REJECT),c.HOLD);self.assertEqual(before,repair.stored(self.s.chat));self.assertTrue(self.w.pending)
 def test_independent_heldout_guard_and_gdscript(self):
  from branch_transfer_fixture069 import OLD as GUARD,SAVE as guard_seed
  for path,source,seed,feedback in [
   ('cost.py',GUARD,guard_seed,"Odrzuc te poprawke: dla 7 i 7 wynik powinien byc 6, zapamietaj"),
   ('fee.gd',b"extends RefCounted\nfunc fee(x: int,y: int) -> int:\n  return x + y + 7\n",SAVE.replace('cost.py','fee.gd'),REJECT),
  ]:
   with self.subTest(path):
    self.w.pending.clear()
    self.chat("Usun zapisane testy w "+path)
    (self.p/path).write_bytes(source);self.chat(seed)
    self.assertIn("po zmianie 3/3",self.chat("Dopasuj wzor w "+path+" do zapisanych testow"))
    result=self.chat(feedback);self.assertIn("wcześniej 3/3, teraz 3/4",result)
    self.assertFalse(self.w.pending);self.assertEqual((self.p/path).read_bytes(),source)
    self.chat("Dopasuj wzor w "+path+" do zapisanych testow");self.assertFalse(self.w.pending)
 def test_parser(self):
  self.assertIsNone(c.request(REJECT+" i wyslij"))
  self.assertIsNone(c.request(REJECT.replace(", zapamietaj","")))
