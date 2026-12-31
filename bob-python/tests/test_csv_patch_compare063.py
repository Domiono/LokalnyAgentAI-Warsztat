import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,csv_patch_compare063 as m
from csv_patch_compare_fixture063 import FILES,Q,PREP,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class CompareTests(unittest.TestCase):
 def test_policy(self):
  with self.assertRaises(ValueError):m.compare("Math.py","def f(a):\n return a\n","def g(a):\n return a\n","a;expected\n1;1\n")
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');w=Workspace(d);s=gui.State(w,memory,NoModel())
   try:
    self.assertIn("Wybierz jedną aktualną poprawkę",s.action("chat_send",{"text":Q})["answer"])
    self.assertIn("Przygotowałem ograniczoną poprawkę",s.action("chat_send",{"text":PREP})["answer"])
    answer=s.action("chat_send",{"text":Q})["answer"]
    self.assertIn(EXPECTED,answer);self.assertIn("Regresje w rekordach 5",answer);self.assertIn("Nie zalecam zapisu",answer)
    self.assertEqual(len(w.pending),1)
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
    (d/"Price.py").write_bytes(FILES["Price.py"]+b"# changed\n")
    self.assertIn("Plik zmienił się",s.action("chat_send",{"text":Q})["answer"])
   finally:memory.db.close()
