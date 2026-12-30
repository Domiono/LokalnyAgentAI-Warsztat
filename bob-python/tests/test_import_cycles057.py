import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,import_cycles057 as t
from cycles_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Cycles(unittest.TestCase):
 def test_graph(self):
  self.assertEqual({'b'},t.imports(FILES['a.py'].decode())[0])
  r=t.report({'a':{'b'},'b':{'c'},'c':{'a'},'d':{'a','math'}},False,1)
  self.assertIn('sprawdzone 4, lokalne powiązania 4, grupy cykli importów 1, pominięte 1',r);self.assertIn('• a, b, c',r);self.assertNotIn('• d',r)
  with self.assertRaises(ValueError):t.imports(FILES['held.py'].decode())
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz cykle importow Python'});self.assertIn('• a, b, c',r['answer']);self.assertIn('pominięte 1',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
