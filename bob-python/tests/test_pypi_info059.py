import json,unittest
import pypi_info059 as t
class PyPI(unittest.TestCase):
 def test_metadata(self):
  raw={'info':{'name':'Example_Pkg','version':'1.2.3','requires_python':'>=3.10'},'urls':[{'packagetype':'bdist_wheel','yanked':False},{'packagetype':'sdist','yanked':False},{'packagetype':'bdist_wheel','yanked':True},{'packagetype':'other','yanked':False}]}
  r=t.parse(json.dumps(raw).encode(),'example-pkg');s=r['links'][0]['snippet'];self.assertIn('Wersja według PyPI: 1.2.3; wymagany Python: >=3.10',s);self.assertIn('aktywne pliki wheel: 1',s);self.assertIn('archiwa źródłowe: 1; wycofane: 1; inne lub niepotwierdzone: 1',s)
  with self.assertRaises(ValueError):t.parse(json.dumps(raw).encode(),'another')
  with self.assertRaises(ValueError):t.check('private_key')
 def test_request(self):
  self.assertEqual(t.request('Sprawdź dystrybucje pakietu godot-parser w PyPI'),'godot-parser');self.assertIsNone(t.request('Zainstaluj pakiet godot-parser w PyPI'));self.assertIsNone(t.request('Sprawdź pakiet godot-parser w PyPI'))
