import unittest
from png_alpha056 import decode
from png_channel_fixture059 import FILES
import png_channel059 as p
class Channel(unittest.TestCase):
 def test_exact(self):
  out,w,h=p.convert(FILES['rgba.png'],'G')
  self.assertEqual((w,h),(2,2));self.assertEqual(decode(out)[2:4],(1,bytes([20,50,80,110])))
  self.assertEqual(decode(p.convert(FILES['rgba.png'],'A')[0])[3],bytes([0,128,255,255]))
 def test_held(self):
  with self.assertRaises(ValueError):p.convert(FILES['rgb.png'],'A')
  self.assertEqual(p.request('Wyodrębnij kanał G z rgba.png jako green.png'),('G','rgba.png','green.png'))
