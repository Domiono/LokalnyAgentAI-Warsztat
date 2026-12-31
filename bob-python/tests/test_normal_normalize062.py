import unittest
from normal_normalize062 import convert,request
from normal_normalize_fixture062 import NORMAL,verify
class Normalize(unittest.TestCase):
 def test_png(self):
  png,w,h,changed,zero,hidden=convert(NORMAL)
  verify(png);self.assertEqual((w,h,changed,zero,hidden),(3,2,2,1,1))
 def test_bad(self):
  with self.assertRaises(ValueError):convert(NORMAL[:-12])
  self.assertEqual(request("Znormalizuj wektory mapy normalnej w pliku normal.png"),"normal.png")
