import unittest,tempfile
from pathlib import Path
import gui,numeric_matrix056 as m
from agent import Workspace,Memory
SOURCE='def total(price, discount):\n    return price * (1 - discount)\n'
CASES='arg1;arg2;expected\n100;0.1;90\n50;0,2;40\n10;0;11\n'
class NoModel:
 def complete(self,*a):raise AssertionError
class Matrix(unittest.TestCase):
 def test_matrix(self):
  r=m.report(SOURCE,CASES,'total','price.py');self.assertIn('Testy z CSV: 3; zgodne 2, niezgodne 1, niepotwierdzone 0',r);self.assertIn('rekord 4: wynik 10, oczekiwany 11',r)
  for csv in ('arg1;expected\n=1;1','arg1;expected\n1;1;2','arg1;expected\n'+('1;1\n'*21)):
   with self.assertRaises(ValueError):m.table(csv)
  self.assertIn('niepotwierdzone 3',m.report('def total(a,b):\n    return unknown(a,b)\n',CASES,'total','price.py'))
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'price.py').write_text(SOURCE);(root/'cases.csv').write_text(CASES)
   memory=Memory(':memory:');s=gui.State(Workspace(root),memory,NoModel())
   r=s.action('chat_send',{'text':'Przetestuj funkcję total w pliku price.py według pliku cases.csv'})['answer']
   self.assertIn('zgodne 2, niezgodne 1',r);self.assertEqual((root/'price.py').read_text(),SOURCE);memory.db.close()
