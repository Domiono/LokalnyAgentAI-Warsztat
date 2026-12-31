import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,csv_function_tests063 as m
from csv_function_tests_fixture063 import FILES,Q,BAD,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class CsvTests(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(m.cases("a;wynik\n1,5;2,5\n",["a"]),[[1.5,2.5]])
  for s in ("b;expected\n1;2\n","a;expected\n1;=2\n","a;expected\n"+"1;2\n"*101):
   with self.assertRaises(ValueError):m.cases(s,["a"])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   memory=Memory(d/'m.sqlite');s=gui.State(Workspace(d),memory,NoModel())
   try:
    answer=s.action("chat_send",{"text":Q})["answer"]
    self.assertIn(EXPECTED,answer);self.assertIn("Rekord 16: wynik 5, oczekiwano 6",answer);self.assertIn("Rekord 17: dzielenie przez zero",answer)
    self.assertIn("Nie potwierdziłem testów CSV",s.action("chat_send",{"text":BAD})["answer"])
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
   finally:memory.db.close()
