import unittest
from texture_edges_repair062 import convert,request
from texture_edges_repair_fixture062 import FILES,verify
class Edges(unittest.TestCase):
 def test_pixels(self):
  raw,w,h=convert(FILES["texture.png"],2);verify(raw)
 def test_held(self):
  with self.assertRaises(ValueError):convert(FILES["alpha.png"],2)
  with self.assertRaises(ValueError):convert(FILES["texture.png"],5)
  self.assertEqual(request("Wyrównaj krawędzie tekstury w pliku texture.png pas 2 px"),("texture.png",2))
