import unittest
from webp_fixture059 import FILES
import webp_info059 as t
class Webp(unittest.TestCase):
 def test_meta(self):
  self.assertEqual(t.inspect(FILES['lossy.webp']),(16,12,'stratny',False,0));self.assertEqual(t.inspect(FILES['alpha.webp']),(7,5,'bezstratny',True,0));self.assertEqual(t.inspect(FILES['animated.webp']),(9,6,'animowany',False,2))
  with self.assertRaises(ValueError):t.inspect(FILES['bad.webp'])
 def test_intent(self):self.assertEqual(t.request('Sprawdź metadane WebP w pliku alpha.webp'),'alpha.webp')
