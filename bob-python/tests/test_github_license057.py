import unittest,json,tempfile
from unittest.mock import patch
from pathlib import Path
import gui,github_license057 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class License(unittest.TestCase):
 def test_parse(self):
  r={'type':'file','path':'LICENSE','html_url':'https://github.com/test/repo/blob/main/LICENSE','license':{'spdx_id':'MIT'},'content':'SECRET FIXTURE NOT EXPOSED'}
  data=t.parse(json.dumps(r).encode(),'test/repo');self.assertEqual('Licencja: MIT',data['links'][0]['label']);self.assertNotIn('SECRET FIXTURE',str(data))
  with self.assertRaises(ValueError):t.parse(json.dumps(dict(r,html_url='https://github.com/other/repo/blob/main/LICENSE')).encode(),'test/repo')
  self.assertIn('nierozpoznana',t.parse(json.dumps(dict(r,license={'spdx_id':'NOASSERTION'})).encode(),'test/repo')['links'][0]['label'])
  with self.assertRaises(ValueError):t.repo_check('test/private_key')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value={'query':'test/repo','provider':'GitHub — metadane licencji publicznego repozytorium','links':[{'label':'Licencja: MIT','url':'https://github.com/test/repo/blob/main/LICENSE','snippet':'Nie importowałem kodu'}]}):
    r=s.action('chat_send',{'text':'Sprawdź licencję repozytorium test/repo'});self.assertIn('Licencja: MIT',r['answer'])
   m.db.close()
