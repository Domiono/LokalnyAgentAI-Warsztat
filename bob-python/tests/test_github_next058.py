import json,base64,hashlib,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,github_file058 as f
class NoModel:
 def complete(self,*a):raise AssertionError
class Next(unittest.TestCase):
 def detail(self,raw,start,end,expected=None):
  r={'type':'file','path':'code.py','size':len(raw),'content':base64.b64encode(raw).decode(),'encoding':'base64','sha':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest(),'html_url':'https://github.com/o/r/blob/main/code.py'}
  return f.parse_detail(json.dumps(r).encode(),'o/r','code.py',start,end,expected)
 def test_next(self):
  raw=b'one\ntwo\nthree\nfour\nfive\n';_,a=self.detail(raw,1,2);self.assertEqual(f.next_range(a),('o/r','code.py',3,4,a['sha']));_,b=self.detail(raw,3,4,a['sha']);self.assertEqual(f.next_range(b)[2:4],(5,5));_,c=self.detail(raw,5,5,a['sha']);self.assertEqual(f.next_range(c),());self.assertIsNone(f.next_range({'kind':'project_read'}))
  with self.assertRaises(ValueError):self.detail(raw+b'changed\n',3,4,a['sha'])
 def test_route_stale(self):
  with tempfile.TemporaryDirectory() as td:
   m=Memory(Path(td)/'m.sqlite');s=gui.State(Workspace(Path(td)),m,NoModel())
   raw=b'one\ntwo\nthree\nfour\n';a=self.detail(raw,1,2);b=self.detail(raw,3,4,a[1]['sha'])
   with patch.object(f,'run_detail',side_effect=[a,b]) as r:
    self.assertIn('2: two',s.action('chat_send',{'text':'Pokaż kod z repozytorium o/r plik code.py wiersze 1-2'})['answer']);self.assertIn('3: three',s.action('chat_send',{'text':'Pokaż kolejne wiersze'})['answer']);self.assertIn('końca',s.action('chat_send',{'text':'Kolejne wiersze'})['answer']);self.assertEqual(r.call_count,2)
   s.action('chat_send',{'text':'Jaki dzień tygodnia 2026-12-30?'});self.assertIn('Najpierw odczytaj',s.action('chat_send',{'text':'Kolejne wiersze'})['answer']);m.db.close()
