import tempfile,unittest
from pathlib import Path
from csv_group055 import request,report,run
from agent import Workspace
class CsvGroups(unittest.TestCase):
 def test_groups(self):
  self.assertEqual(request("Podsumuj kolumnę kwota według kolumny kategoria w pliku dane.csv"),("dane.csv","kwota","kategoria"))
  raw='kategoria;kwota\nA;10,25\nB;5\nA;2,75\nB;=SUM(1)\n;4\nA;\nA;1;2\n'
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'dane.csv';p.write_text(raw);before=p.read_bytes()
   text=run(Workspace(d),'dane.csv','kwota','kategoria')
   self.assertIn('2 grup, 3 poprawnych rekordów; razem 18',text);self.assertIn('A: 13 (2 rekordów)',text);self.assertIn('B: 5 (1 rekordów)',text)
   self.assertIn('puste wartości 1, nieliczbowe 1, brak/nieobsługiwana nazwa grupy 1, zły układ 1',text)
   self.assertEqual(p.read_bytes(),before)
  self.assertIn('dwa różne',report('a;a;b\n1;2;3','a','b'))
  self.assertIn('chronionego',report('token;v\nabc;1','v','token'))
