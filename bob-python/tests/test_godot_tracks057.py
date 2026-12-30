import unittest,tempfile
from pathlib import Path
import gui,godot_tracks057 as t
from agent import Workspace,Memory
from tracks_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Tracks(unittest.TestCase):
 def test_targets(self):
  r=t.report(FILES['motion.tres'].decode(),FILES['target.tscn'].decode())
  self.assertIn('obecne węzły 3, brak w deklaracjach 1, niepotwierdzone 1',r)
  self.assertIn('ścieżka 2 (wiersz 31)',r)
  self.assertIn('obecne węzły 3, brak w deklaracjach 0, niepotwierdzone 2',t.report(FILES['motion.tres'].decode(),FILES['instance.tscn'].decode()))
  with self.assertRaises(ValueError):t.report(FILES['duplicate.tres'].decode(),FILES['target.tscn'].decode())
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz cele sciezek animacji motion.tres w scenie target.tscn'});self.assertIn('brak w deklaracjach 1',r['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
