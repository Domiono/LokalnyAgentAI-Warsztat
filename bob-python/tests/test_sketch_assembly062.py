import unittest
from sketch_assembly062 import request,build
from sketch_assembly_fixture062 import GOOD,BAD,OVERHANG,verify
class Assembly(unittest.TestCase):
 def test_geometry(self):
  verify(build(request(GOOD)))
  for bad in (BAD,OVERHANG,GOOD.replace("na czesci baza","na czesci missing")):
   with self.assertRaises(ValueError):build(request(bad))
 def test_scope(self):
  self.assertIsNone(request("Dodaj do szkicu 3D walec drążek 3x3x25 cm na części podstawa"))
  self.assertEqual(request("Zbuduj szkic 3D z bryl: box baza 30x20x2 cm"),())
