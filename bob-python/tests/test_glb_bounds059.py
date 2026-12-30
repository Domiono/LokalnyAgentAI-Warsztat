import unittest
import glb_bounds059 as b
from glb_bounds_fixture059 import FILES
class Bounds(unittest.TestCase):
 def test_actual(self):
  data=FILES['bounds.glb'];r=b.inspect(lambda o,n:data[o:o+n],len(data))
  self.assertIn('potwierdzone wymiary prymitywów 1, niepotwierdzone 1',r)
  self.assertIn('2.000 × 3.000 × 4.000',r)
  self.assertIn('min/max deklarowane różnią się',r)
  self.assertNotIn('99.000',r)
 def test_held(self):
  data=FILES['bad.glb']
  with self.assertRaises(ValueError):b.inspect(lambda o,n:data[o:o+n],len(data))
  self.assertEqual('bounds.glb',b.request('Sprawdź wymiary siatek GLB w pliku bounds.glb'))
  self.assertIsNone(b.request('Sprawdź wymiary siatek GLB'))
