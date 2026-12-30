import unittest,json,tempfile
from unittest.mock import patch
from pathlib import Path
import gui,github_release056 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Release(unittest.TestCase):
 def test_parse(self):
  r={'draft':False,'prerelease':False,'tag_name':'v1.2','html_url':'https://github.com/test/repo/releases/tag/v1.2','published_at':'2026-01-01T10:00:00Z','assets':[{},{}]}
  data=t.parse(json.dumps(r).encode(),'test/repo');self.assertIn('plików wydania: 2',data['links'][0]['snippet'])
  with self.assertRaises(ValueError):t.parse(json.dumps(dict(r,prerelease=True)).encode(),'test/repo')
  with self.assertRaises(ValueError):t.parse(json.dumps(dict(r,html_url='https://github.com/other/repo/releases/tag/v1.2')).encode(),'test/repo')
  with self.assertRaises(ValueError):t.repo_check('test/private_key')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value={'query':'test/repo','provider':'GitHub — najnowsze stabilne wydanie','links':[{'label':'Wydanie v1.2','url':'https://github.com/test/repo/releases/tag/v1.2','snippet':'Nie pobrałem plików'}]}):
    r=s.action('chat_send',{'text':'Sprawdź najnowsze wydanie repozytorium test/repo'});self.assertIn('Wydanie v1.2',r['answer'])
   m.db.close()
