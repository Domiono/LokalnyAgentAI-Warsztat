import json,unittest
import npm_info059 as t
class Npm(unittest.TestCase):
 def test_metadata(self):
  raw={'name':'@example/pkg','version':'1.2.3','engines':{'node':'>=18 || ^20.1.0'},'dependencies':{'a':'^1'},'peerDependencies':{'b':'2'},'optionalDependencies':{},'deprecated':'old'}
  r=t.parse(json.dumps(raw).encode(),'@example/pkg');s=r['links'][0]['snippet'];self.assertIn('Wersja z tagu latest: 1.2.3; wymagany Node.js: >=18 || ^20.1.0',s);self.assertIn('zależności: 1, peer: 1, opcjonalne: 0; oznaczone jako przestarzałe',s);self.assertIn('%40example%2Fpkg',r['links'][0]['url'])
  with self.assertRaises(ValueError):t.parse(json.dumps(raw).encode(),'other')
  with self.assertRaises(ValueError):t.check('private_key')
 def test_request(self):self.assertEqual(t.request('Sprawdź zależności pakietu vite w npm'),'vite');self.assertIsNone(t.request('Zainstaluj pakiet vite w npm'));self.assertIsNone(t.request('Sprawdź pakiet express w npm'));self.assertEqual(t.request('Sprawdź pakiet @types/node w npm'),'@types/node')
