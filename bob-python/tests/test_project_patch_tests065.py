import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,project_patch_tests065 as m
from project_patch_tests_fixture065 import *
class NoModel:
 def complete(self,*args):raise AssertionError
class ProjectPatchTests(unittest.TestCase):
 def fixture(self,go):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():(root/k).write_bytes(v)
   w=Workspace(root);mem=Memory(":memory:");s=gui.State(w,mem,NoModel())
   try:
    for q in (SAVE1,SAVE2):self.assertIn("Zapamiętałem testy dla",s.action("chat_send",{"text":q})["answer"])
    go(root,w,s,mem)
   finally:mem.db.close()
 def history(self,mem):
  return mem.db.execute("SELECT value FROM chat_options WHERE name=?",(m.KEY,)).fetchone()[0]
 def test_real_chat_single(self):
  def go(root,w,s,mem):
   saved=self.history(mem);self.assertIn(m.BAD,s.action("chat_send",{"text":Q})["answer"])
   self.assertIn("Przygotowałem ograniczoną poprawkę",s.action("chat_send",{"text":PREP})["answer"])
   answer=s.action("chat_send",{"text":Q})["answer"]
   self.assertIn(EXPECTED,answer);self.assertIn("Nie zalecam",answer)
   self.assertEqual(self.history(mem),saved);self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
   (root/"Price.py").write_bytes(FILES["Price.py"]+b"# changed\n")
   self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
  self.fixture(go)
 def test_actual_group_overlay(self):
  def go(root,w,s,mem):
   saved=self.history(mem);w.propose_group(w.group_snapshot(list(FILES)),GROUP)
   answer=s.action("chat_send",{"text":Q})["answer"]
   self.assertIn(GROUP_EXPECTED,answer);self.assertIn("Other.py: przed 2/2, po 0/2",answer)
   self.assertEqual(self.history(mem),saved);self.assertEqual({k:(root/k).read_bytes() for k in FILES},FILES)
   (root/"Other.py").write_bytes(FILES["Other.py"]+b"# changed\n")
   self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
  self.fixture(go)
 def test_untested_and_uncomparable(self):
  def go(root,w,s,mem):
   (root/"Untested.py").write_text("x=1")
   w.propose_group(w.group_snapshot(["Price.py","Untested.py"]),{"Price.py":"def discount(a,b,c):\n return 0\n","Untested.py":"x=2"})
   answer=s.action("chat_send",{"text":Q})["answer"]
   self.assertIn("niepotwierdzone pliki 1; zmieniane bez zapisanych testów 1",answer)
   self.assertIn("Nieporównywalne testy: Price.py",answer);self.assertIn("Brak zapisanych przypadków: Untested.py",answer)
  self.fixture(go)
 def test_history_race(self):
  def go(root,w,s,mem):
   w.propose("Price.py",GROUP["Price.py"]);actual=m.report
   def race(*a,**kw):
    r=actual(*a,**kw);mem.db.execute("UPDATE chat_options SET value='{}' WHERE name=?",(m.KEY,));return r
   with patch.object(m,"report",side_effect=race):self.assertIn(m.STALE,s.action("chat_send",{"text":Q})["answer"])
  self.fixture(go)
