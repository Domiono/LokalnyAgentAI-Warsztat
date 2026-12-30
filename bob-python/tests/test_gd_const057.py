import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,gd_const057 as t
from const_fixture057 import ORIGINAL,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class Const(unittest.TestCase):
 def test_exact(self):
  self.assertEqual(t.repair(ORIGINAL.decode(),'UI_SPEED','2.5','3.5').encode(),EXPECTED)
  for source,old,new in [(ORIGINAL.decode(),'2.0','3.5'),(ORIGINAL.decode(),'2.5','3'),(ORIGINAL.decode()+'const UI_SPEED = 2.5\n','2.5','3.5')]:
   with self.assertRaises(ValueError):t.repair(source,'UI_SPEED',old,new)
 def test_approval(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'menu.gd';p.write_bytes(ORIGINAL)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Zmien stala UI_SPEED z 2.5 na 3.5 w pliku menu.gd'})
   self.assertIn('Przygotowałem zmianę stałej',r['answer']);self.assertEqual(p.read_bytes(),ORIGINAL)
   proposal=next(iter(s.w.pending));s.w.apply(proposal);self.assertEqual(p.read_bytes(),EXPECTED);m.db.close()
