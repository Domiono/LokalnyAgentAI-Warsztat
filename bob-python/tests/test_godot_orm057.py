import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_orm057 as t
from orm_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Orm(unittest.TestCase):
 def test_wiring(self):
  for n,s in [('good.tres','zgodne 3, niezgodne 0, niepotwierdzone 0'),('swapped.tres','zgodne 1, niezgodne 2, niepotwierdzone 0'),('indirect.tres','zgodne 2, niezgodne 0, niepotwierdzone 1'),('orm.tres','wskazana tekstura jest w slocie orm_texture')]:
   self.assertIn(s,t.report(FILES[n].decode(),'packed.png'))
  with self.assertRaises(ValueError):t.report(FILES['shader.tres'].decode(),'packed.png')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz ORM w materiale swapped.tres z tekstura packed.png'})
   self.assertIn('zgodne 1, niezgodne 2',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
