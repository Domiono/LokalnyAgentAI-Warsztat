import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,csv_keys057 as t
from keys_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Keys(unittest.TestCase):
 def test_counts(self):
  r=t.report(FILES['stock.csv'].decode(),'id')
  self.assertIn('grupy powtórzeń 2, rekordy w grupach 5, nadmiarowe rekordy 3. Puste klucze 1, zły układ 1',r)
  self.assertIn('Numery rekordów: 2, 4, 6',r);self.assertIn('Numery rekordów: 3, 8',r);self.assertNotIn('three',r)
  self.assertIn('Wymagany jeden jednoznaczny',t.report(FILES['ambiguous.csv'].decode(),'id'))
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz duplikaty w kolumnie id w pliku stock.csv'})
   self.assertIn('nadmiarowe rekordy 3',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
