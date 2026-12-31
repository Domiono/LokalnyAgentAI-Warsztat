import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,csv_learning063 as m
from csv_learning_fixture063 import FILES,Q,CONFLICT,TOOMANY,REPEAT,NEW
class NoModel:
 def complete(self,*a):raise AssertionError
class Learning(unittest.TestCase):
 def test_policy(self):
  self.assertIsNone(m.request("Zapamietaj testy w Math.py dla 1 i 2 wynik 3"))
  self.assertEqual(m.request(Q),("Math.py","Tests.csv"))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    self.assertIn("Nie zapisałem",s.action("chat_send",{"text":TOOMANY})["answer"])
    answer=s.action("chat_send",{"text":Q})["answer"];self.assertIn("Zaliczone 3/3",answer);self.assertIn("nie trening wag",answer)
    self.assertIn("Te same argumenty",s.action("chat_send",{"text":CONFLICT})["answer"])
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:memory.db.close()
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    (d/"Math.py").write_bytes(NEW)
    answer=s.action("chat_send",{"text":REPEAT})["answer"];self.assertIn("Zaliczone 1/3",answer);self.assertIn("Wcześniej działały, teraz zawodzą: 2",answer)
   finally:memory.db.close()
