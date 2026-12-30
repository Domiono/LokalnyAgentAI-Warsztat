import json,unittest,time
from unittest.mock import patch
import package_registry056 as p
class Registry(unittest.TestCase):
 def setUp(self):p.CACHE.clear()
 def tearDown(self):p.CACHE.clear()
 def test_commands(self):
  self.assertEqual(p.request('Sprawdź wersję pakietu requests w PyPI'),('pypi','requests'))
  self.assertEqual(p.request('Sprawdz pakiet express w npm'),('npm','express'))
  self.assertIsNone(p.request('Zainstaluj pakiet express w npm'))
  self.assertIsNone(p.request('Sprawdz pakiet private_token w npm'))
 def test_parse_identity_and_metadata(self):
  a=json.dumps({'info':{'name':'My_Package','version':'1.2.3','requires_python':'>=3.10','license_expression':'MIT'}}).encode()
  text,url=p.parse(a,'pypi','my-package');self.assertIn('wersja 1.2.3',text);self.assertIn('Python: >=3.10',text);self.assertEqual(url,'https://pypi.org/project/my-package/')
  b=json.dumps({'name':'express','version':'1.2.3','engines':{'node':'>=18'},'license':'MIT','scripts':{'install':'do not run'}}).encode()
  text,url=p.parse(b,'npm','express');self.assertIn('Node.js: >=18',text);self.assertNotIn('do not run',text)
  with self.assertRaises(ValueError):p.parse(b,'npm','other')
 def test_cache(self):
  p.CACHE[('pypi','sample')]=(time.monotonic(),'fixture','https://pypi.org/project/sample/')
  with patch('public_web.pinned_ip',side_effect=AssertionError):self.assertIn('bez ponownego połączenia',p.run('pypi','sample')[0])
