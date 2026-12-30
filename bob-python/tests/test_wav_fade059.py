import unittest
from wav_fade_fixture059 import FILES,EXPECTED
import wav_fade059 as t
class Fade(unittest.TestCase):
 def test_exact(self):
  out,frames,rate,fade=t.convert(FILES['edge.wav'],1);self.assertEqual(out,EXPECTED);self.assertEqual((frames,rate,fade),(20,8000,8))
  with self.assertRaises(ValueError):t.convert(FILES['short.wav'],1)
  with self.assertRaises(ValueError):t.convert(FILES['edge.wav'],0)
 def test_intent(self):
  self.assertEqual(t.request('Dodaj wyciszenie początku i końca 1 ms w edge.wav jako output.wav'),('edge.wav','output.wav',1))
