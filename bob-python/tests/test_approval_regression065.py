import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,approval_regression065 as guard
from project_patch_tests_fixture065 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class Approval(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.w=Workspace(self.root);self.s=gui.State(self.w,self.mem,NoModel())
  for q in (SAVE1,SAVE2):self.s.action("chat_send",{"text":q})
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def originals(self):
  self.assertEqual({k:(self.root/k).read_bytes() for k in FILES},FILES)
 def test_actual_single_approval_blocked_even_same_pass_count(self):
  self.s.action("chat_send",{"text":PREP})
  key=next(iter(self.w.pending));before=guard.stored(self.s.chat)
  got=self.s.action("apply",{"id":key})["answer"]
  self.assertIn("Zatrzymałem zapis: potwierdzone regresje zapisanych prób: 1",got)
  self.assertIn(key,self.w.pending);self.originals();self.assertEqual(before,guard.stored(self.s.chat))
 def test_actual_group_atomic_hold(self):
  key=self.w.propose_group(self.w.group_snapshot(list(FILES)),GROUP)["proposal"]
  got=self.s.action("apply",{"id":key})["answer"]
  self.assertIn("regresje zapisanych prób: 3",got);self.assertIn(key,self.w.groups);self.originals()
 def test_unknown_allows_with_status_and_no_test_data_update(self):
  p=self.w.propose("Other.py","def average(a,b,c=1):\n return 0\n")["proposal"]
  before=guard.stored(self.s.chat)
  got=self.s.action("apply",{"id":p})["answer"]
  self.assertIn("nieporównywalne 1",got);self.assertIn("Zapisano Other.py",got);self.assertEqual(before,guard.stored(self.s.chat))
 def test_safe_candidate_allowed(self):
  p=self.w.propose("Price.py","def discount(a,b):\n return a*(1-b) + 0\n")["proposal"]
  got=self.s.action("apply",{"id":p})["answer"]
  self.assertIn("2 porównanych, brak potwierdzonej regresji",got);self.assertFalse(self.w.pending)
 def test_history_race_holds(self):
  p=self.w.propose("Price.py",GROUP["Price.py"])["proposal"];original=guard.evaluate
  def race(*a,**kw):
   ans=original(*a,**kw);self.mem.db.execute("UPDATE chat_options SET value='{}' WHERE name='saved_math_cases059'");return ans
  with patch.object(guard,"evaluate",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Zapis zatrzymany"):self.s.action("apply",{"id":p})
  self.originals()
 def test_pending_replacement_race_holds(self):
  p=self.w.propose("Price.py",GROUP["Price.py"])["proposal"];original=guard.evaluate
  def race(*a,**kw):
   ans=original(*a,**kw);self.w.pending[p]=dict(self.w.pending[p]);return ans
  with patch.object(guard,"evaluate",side_effect=race):
   with self.assertRaisesRegex(ValueError,"Zapis zatrzymany"):self.s.action("apply",{"id":p})
  self.originals()
