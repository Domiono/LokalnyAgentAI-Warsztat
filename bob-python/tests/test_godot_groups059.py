import unittest
import godot_groups059 as t
from godot_groups_fixture059 import FILES
class Groups(unittest.TestCase):
 def test_groups(self):
  r=t.report(FILES['demo.gd'].decode(),FILES['town.tscn'].decode());self.assertIn('scenie: 2, sprawdzone węzły 3, niepotwierdzone nagłówki 1. Wywołania z jawną grupą 2, bez jawnej deklaracji 1',r);self.assertIn('pedestrians — jawne węzły 2',r)
  with self.assertRaises(ValueError):t.report(FILES['demo.gd'].decode(),'bad')
 def test_request(self):self.assertEqual(t.request('Sprawdź grupy skryptu demo.gd w scenie town.tscn'),('demo.gd','town.tscn'))
