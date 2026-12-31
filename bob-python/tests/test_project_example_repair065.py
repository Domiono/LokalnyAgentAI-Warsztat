import unittest,tempfile
from pathlib import Path
import gui,project_example_repair065 as m
from agent import Workspace,Memory
from project_example_repair_fixture065 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class RepairProject(unittest.TestCase):
 def fixture(self,go,add_test=True):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:
    for q in (SAVE1,SAVE2) if add_test else (SAVE1,):self.assertIn("Zapamiętałem testy dla",s.action("chat_send",{"text":q})["answer"])
    go(root,w,s,mem)
   finally:mem.db.close()
 def test_whole_group_actual_approval(self):
  def go(root,w,s,mem):
   saved=m.stored(s.chat);self.assertIn(EXPECTED,s.action("chat_send",{"text":Q})["answer"])
   self.assertEqual(len(w.groups),1);self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
   group=next(iter(w.groups));s.action("apply",{"id":group})
   self.assertEqual({k:(root/k).read_bytes() for k in FILES},REPAIRED);self.assertEqual(m.stored(s.chat),saved)
  self.fixture(go)
 def test_stale_tests_held_at_approval_and_remote_blocked(self):
  def go(root,w,s,mem):
   self.assertIn(EXPECTED,s.action("chat_send",{"text":Q})["answer"]);group=next(iter(w.groups))
   s.repo=object()
   with self.assertRaisesRegex(ValueError,"lokalnych testów"):s.action("gh_plan_file",{"id":group})
   s.action("chat_send",{"text":"Zapisz testy w Cost.py dla 1 i 1 wynik 99"})
   with self.assertRaisesRegex(ValueError,"zmieniły się"):s.action("apply",{"id":group})
   self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
  self.fixture(go)
 def test_incomplete_group_held(self):
  def go(root,w,s,mem):
   s.action("chat_send",{"text":"Zapisz testy w Average.py dla 2 i 1 wynik 99"})
   self.assertIn("Nie przygotowałem częściowej poprawki",s.action("chat_send",{"text":Q})["answer"])
   self.assertFalse(w.pending);self.assertFalse(w.groups);self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
  self.fixture(go)
 def test_single_actual_and_stale_other_test(self):
  def go(root,w,s,mem):
   self.assertIn("Znalazłem jedną poprawkę dla każdego z 1 plików",s.action("chat_send",{"text":Q})["answer"])
   key=next(iter(w.pending))
   s.action("chat_send",{"text":SAVE2})
   with self.assertRaisesRegex(ValueError,"zmieniły się"):s.action("apply",{"id":key})
   self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
  self.fixture(go,False)
