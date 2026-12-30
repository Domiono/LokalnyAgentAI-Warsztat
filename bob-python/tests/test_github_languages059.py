import json,unittest
import github_languages059 as t
class Languages(unittest.TestCase):
 def test_parse(self):
  data=t.parse(json.dumps({'C++':75,'Python':25}).encode(),'test/repo')
  self.assertIn('C++: 75 B (75.0%)',data['links'][0]['snippet'])
  self.assertIn('Python: 25 B (25.0%)',data['links'][0]['snippet'])
  self.assertIn('Łącznie 100 B',data['links'][0]['snippet'])
  for bad in [{},{'Py':0},{'Py':True},{'Py':-2},{'<script>':100},{'Py':1.5}]:
   with self.assertRaises(ValueError):t.parse(json.dumps(bad).encode(),'test/repo')
 def test_request(self):
  self.assertEqual(t.request('Sprawdź języki repozytorium godotengine/godot'),'godotengine/godot')
  self.assertEqual(t.request('Z jakich języków korzysta repozytorium godotengine/godot?'),'godotengine/godot')
  self.assertIsNone(t.request('Sprawdź języki mojego repozytorium'))
