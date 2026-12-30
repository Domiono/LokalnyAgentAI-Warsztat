import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,csv_match057 as t
from match_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Match(unittest.TestCase):
 def test_sets(self):
  r=t.report(FILES['old.csv'].decode(),FILES['new.csv'].decode(),'id')
  self.assertIn('wspólne 1, tylko pierwszy 2, tylko drugi 2',r)
  self.assertIn('Pierwszy: unikalne klucze 3, powtórzone grupy 1, puste 1, zły układ 1',r)
  self.assertIn('Drugi: unikalne klucze 3, powtórzone grupy 1, puste 0, zły układ 0',r)
  self.assertIn('tylko pierwszy — numery rekordów: 3, 5',r);self.assertIn('tylko drugi — numery rekordów: 3, 4, 5',r);self.assertNotIn('fourth',r)
  with self.assertRaises(ValueError):t.report(FILES['old.csv'].decode(),FILES['bad.csv'].decode(),'id')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Porownaj klucze kolumny id w plikach old.csv i new.csv'})
   self.assertIn('wspólne 1, tylko pierwszy 2, tylko drugi 2',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
