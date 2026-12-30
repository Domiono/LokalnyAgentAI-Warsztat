import unittest
import glb_indices059 as g
from glb_indices_fixture059 import FILES
class Indices(unittest.TestCase):
 def test_actual(self):
  data=FILES['indices.glb'];r=g.inspect(lambda o,n:data[o:o+n],len(data))
  self.assertIn('poprawne zakresowo 1, błędne 1, niepotwierdzone 1',r)
  self.assertIn('największy 3, deklarowane pozycje 3, poza zakresem 1',r)
 def test_held(self):
  data=FILES['bad.glb']
  with self.assertRaises(ValueError):g.inspect(lambda o,n:data[o:o+n],len(data))
  self.assertEqual('indices.glb',g.request('Sprawdź indeksy siatek GLB w pliku indices.glb'))
