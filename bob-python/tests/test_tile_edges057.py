import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,tile_edges057 as t
from edges_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Edges(unittest.TestCase):
 def test_samples(self):
  r=t.report(FILES['tile.png']);self.assertIn('różne pary 2/2, średnia różnica 7.50, maks. 10',r);self.assertIn('różne pary 3/3, średnia różnica 15.00, maks. 20',r)
  self.assertIn('różne pary 2/2',r);self.assertIn('nie potwierdzenie bezszwowości',r)
  self.assertIn('różne pary 0/2, średnia różnica 0.00, maks. 0',t.report(FILES['flat.png']))
  with self.assertRaises(ValueError):t.report(FILES['bad.png'])
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz krawedzie tekstury w pliku tile.png'});self.assertIn('średnia różnica 7.50',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
