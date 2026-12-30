import unittest
from dependencies055 import request,req_report,npm_report
class Dependencies(unittest.TestCase):
 def test_requirements(self):
  self.assertEqual(request("Sprawdź zależności w pliku requirements.txt"),"requirements.txt")
  r=req_report('numpy==1.2.3\nfoo>=2\nbar\nfoo==3\n-r private.txt\nbad @ https://test.example/key\n')
  self.assertIn('3; dokładne wersje 1; zakresy 1; bez wersji 1; powtórzenia 1; nierozpoznane 2',r)
  self.assertNotIn('private.txt',r);self.assertNotIn('https://',r)
 def test_package(self):
  r=npm_report('{"dependencies":{"alpha":"1.0.0","beta":"^2.0.0","unsafe":"https://example.org/a"},"devDependencies":{"alpha":"1.0.1"},"scripts":{"x":"do not execute"}}')
  self.assertIn('2; dokładne wersje 1; zakresy lub tagi 1; powtórzenia między sekcjami 1; nierozpoznane 1; deklaracje skryptów 1',r)
  self.assertNotIn('do not execute',r);self.assertNotIn('https://',r)
  with self.assertRaises(ValueError):npm_report('{"dependencies":{},"dependencies":{}}')
