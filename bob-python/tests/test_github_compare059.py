import json,unittest
import github_compare059 as t
A='a'*40; B='b'*40
def raw(**changes):
 d={'base_commit':{'sha':A},'status':'ahead','ahead_by':1,'behind_by':0,'total_commits':1,'files':[{'filename':'src/example.py','status':'modified','patch':'UNTRUSTED PATCH'},{'filename':'private_key','status':'added'}]};d.update(changes);return json.dumps(d).encode()
class Compare(unittest.TestCase):
 def test_parse(self):
  r=t.parse(raw(),'example/repo',A,B);s=r['links'][0]['snippet']
  self.assertIn('do przodu: 1; do tyłu: 0',s);self.assertIn('src/example.py (modified)',s);self.assertNotIn('UNTRUSTED PATCH',s);self.assertNotIn('private_key',s)
  self.assertTrue(r['links'][0]['url'].endswith(B))
  for bad in [raw(status='identical'),raw(ahead_by=True),raw(base_commit={'sha':B}),raw(files={}),raw(files=[{}]*301)]:
   with self.assertRaises(ValueError):t.parse(bad,'example/repo',A,B)
 def test_request(self):
  self.assertEqual(t.request(f'Porównaj commity w repozytorium example/repo {A} z {B}'),('example/repo',A,B))
  self.assertIsNone(t.request('Porównaj commity w repozytorium example/repo main dev'))
  with self.assertRaises(ValueError):t.check('example/private_key',A,B)
