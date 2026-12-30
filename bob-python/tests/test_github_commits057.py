import unittest,json,tempfile
from unittest.mock import patch
from pathlib import Path
import gui,github_commits057 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Commits(unittest.TestCase):
 def test_parse(self):
  sha='a'*40
  r={'sha':sha,'html_url':'https://github.com/test/repo/commit/'+sha,'commit':{'committer':{'date':'2026-01-02T03:04:05Z','email':'unshown@example.test'},'message':'Fix sample\nNot shown body'}}
  d=t.parse(json.dumps([r,r]).encode(),'test/repo','main');self.assertEqual(len(d['links']),1);self.assertEqual(d['links'][0]['label'],'aaaaaaaa — Fix sample');self.assertNotIn('unshown',str(d));self.assertNotIn('Not shown',str(d))
  with self.assertRaises(ValueError):t.parse(json.dumps([dict(r,html_url='https://github.com/other/repo/commit/'+sha)]).encode(),'test/repo','main')
  for branch in ['private_key','a/../b','a//b','a/']:
   with self.assertRaises(ValueError):t.check('test/repo',branch)
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value={'query':'test/repo — main','provider':'GitHub — ostatnie publiczne commity (maks. 5)','links':[{'label':'Fix sample','url':'https://github.com/test/repo/commit/'+'a'*40,'snippet':'Data committera: 2026-01-02T03:04:05Z.'}]}) as mock:
    r=s.action('chat_send',{'text':'Pokaż ostatnie commity repozytorium test/repo na gałęzi main'});self.assertIn('Fix sample',r['answer']);mock.assert_called_once_with('test/repo','main')
   m.db.close()
