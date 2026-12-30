import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,json_values057 as t
from values_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Values(unittest.TestCase):
 def test_scalars(self):
  r=t.report(FILES['old.json'].decode(),FILES['new.json'].decode())
  self.assertIn('zmienione wartości skalarne 3, zmienione typy 1, ścieżki tylko w pierwszym 1, tylko w drugim 1',r)
  self.assertIn('zmiana: /arr/1',r);self.assertIn('zmiana: /s',r);self.assertNotIn('/secret',r);self.assertNotIn('zmiana: /same',r)
  with self.assertRaises(ValueError):t.report(FILES['bad.json'].decode(),'{}')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Porownaj wartosci JSON old.json i new.json'})
   self.assertIn('zmienione wartości skalarne 3',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
