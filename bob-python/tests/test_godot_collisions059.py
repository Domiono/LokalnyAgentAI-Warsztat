import unittest
import godot_collisions059 as c
from godot_collisions_fixture059 import SCENE
class Collision(unittest.TestCase):
 def test_shape(self):
  r=c.report(SCENE)
  self.assertIn('węzły 4, jawne odwołania 1, brak jawnego shape 1, wyłączone 1, niepotwierdzone 1',r)
  self.assertIn('niepotwierdzone odwołanie shape',r)
 def test_held(self):
  with self.assertRaises(ValueError):c.report('broken')
  self.assertEqual('collision.tscn',c.request('Sprawdź kształty kolizji w scenie collision.tscn'))
  self.assertIn('wynik ograniczony',c.report(SCENE+'\n[node name="Instance" parent="." instance=ExtResource("1")]'))
