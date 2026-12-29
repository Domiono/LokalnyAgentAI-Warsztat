import unittest
from json_shape052 import report,request
class JsonShapeTests(unittest.TestCase):
 def test_shape_not_values(self):
  a='{"removed":true,"nested":{"number":1,"a/b":"VALUE_ONE"},"arr":[1],"same":"VALUE_ONE"}'
  b='{"added":null,"nested":{"number":"VALUE_TWO","a/b":{"x":2}},"arr":[{"new":2}],"same":"VALUE_TWO"}'
  r=report(a,b)
  self.assertIn("usunięte ścieżki 1, nowe 2, zmienione typy 2",r)
  self.assertIn("/nested/a~1b — tekst → obiekt",r)
  self.assertNotIn("VALUE_ONE",r);self.assertNotIn("VALUE_TWO",r);self.assertNotIn("/arr/new",r)
  self.assertIn("zmienione typy 0",report('{"a":1e3000}','{"a":4}'))
  self.assertEqual(request("Porównaj strukturę plików a.json i b.json"),("a.json","b.json"))
 def test_invalid_duplicate_limit(self):
  for bad in ['{"a":1,"\\u0061":2}','[1,]','{' + ','.join('"k%d":0'%i for i in range(1000))+'}']:
   with self.assertRaises(ValueError):report(bad,'{}')
