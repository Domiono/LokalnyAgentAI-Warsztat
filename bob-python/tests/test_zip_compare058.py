import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,zip_compare058 as z
from zip_compare_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Compare(unittest.TestCase):
 def test_compare(self):
  def index(b):return z.index(lambda off,n:b[off:off+n],len(b))
  a=z.report(index(FILES['old.zip']),index(FILES['new.zip']));self.assertIn('dodane 1, usunięte 1, zmienione 1, zgodne rozmiarem i CRC-32 1',a);self.assertIn('Zmienione: changed.txt',a);self.assertIn('nie dowodzą identyczności',a)
  with self.assertRaises(ValueError):index(FILES['bad.zip'])
  self.assertEqual(z.request('Porownaj archiwa old.zip i new.zip'),('old.zip','new.zip'))
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel())
   a=s.action('chat_send',{'text':'Porównaj archiwa old.zip i new.zip'})['answer'];self.assertIn('dodane 1',a)
   self.assertIn('Nie potwierdziłem porównania',s.action('chat_send',{'text':'Porównaj archiwa old.zip i bad.zip'})['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});self.assertFalse((root/'same.txt').exists());m.db.close()
