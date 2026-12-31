import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,python_cycles063 as m
from python_cycles_fixture063 import FILES,Q,CLEAN,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class Cycles(unittest.TestCase):
 def test_policy(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   a=m.run(Workspace(d),"Start.py");self.assertIn(EXPECTED,a);self.assertNotIn("Orphan.py",a)
   self.assertIn("Zakres niepełny",a)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    a=s.action("chat_send",{"text":Q})["answer"]
    for x in (EXPECTED,"A.py:2 → B.py","B.py:1 → A.py","C.py:1 → C.py","Zakres niepełny"):self.assertIn(x,a)
    self.assertNotIn("Orphan.py",a);self.assertIn("cykliczne grupy 0",s.action("chat_send",{"text":CLEAN})["answer"])
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:memory.db.close()
