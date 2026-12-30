import unittest,json,tempfile
from unittest.mock import patch
from pathlib import Path
import gui,crossref057 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Crossref(unittest.TestCase):
 def test_parse(self):
  r={'DOI':'10.1234/abc','title':['Paper'],'published':{'date-parts':[[2020,1]]},'container-title':['Journal'],'abstract':'UNREAD ABSTRACT'}
  data=t.parse(json.dumps({'status':'ok','message':{'items':[r,r,dict(r,DOI='https://evil.example')]}}).encode(),'research')
  self.assertEqual(len(data['links']),1);self.assertEqual(data['links'][0]['url'],'https://doi.org/10.1234/abc');self.assertIn('Rok 2020',data['links'][0]['snippet']);self.assertNotIn('UNREAD ABSTRACT',str(data))
  with self.assertRaises(ValueError):t.parse(b'{"status":"error"}','research')
  with self.assertRaises(ValueError):t.search('token abc')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'search',return_value={'query':'research','provider':'Crossref — publiczne metadane publikacji','links':[{'label':'Paper','url':'https://doi.org/10.1234/abc','snippet':'Metadane publikacji'}]}):
    r=s.action('chat_send',{'text':'Znajdź publikacje naukowe o research'});self.assertIn('https://doi.org/10.1234/abc',r['answer'])
   m.db.close()
