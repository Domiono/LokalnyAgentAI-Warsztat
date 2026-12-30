import unittest
from glb_weights059 import inspect,request
from glb_weights_fixture059 import FILES
class Weights(unittest.TestCase):
 def test_weights(self):
  raw=FILES['weights.glb'];result=inspect(lambda o,n:raw[o:o+n],len(raw));self.assertIn('wagi w tolerancji 1, z odchyleniami 1, niepotwierdzone 1, bez wag 1',result);self.assertIn('suma poza 0.98–1.02: 1, zerowe wagi 1',result)
 def test_held(self):
  self.assertEqual(request('Sprawdź wagi szkieletu GLB w pliku weights.glb'),'weights.glb')
  with self.assertRaises(ValueError):inspect(lambda o,n:b'',6)
