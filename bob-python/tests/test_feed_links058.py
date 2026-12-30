import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,feed_links058 as f,source_links053
SNIP='Data zadeklarowana w kanale: 2026-01-01. Tylko metadane; nie odczytałem artykułu.'
class NoModel:
 def complete(self,*a):raise AssertionError
class FeedLinks(unittest.TestCase):
 def test_valid(self):
  a={'kind':'search','scope':'feed','query':'https://example.com/feed/','links':[{'url':'https://example.com/a','snippet':SNIP},{'url':'https://example.org/b','snippet':SNIP},{'url':'https://example.com/file.zip','snippet':SNIP},{'url':'https://example.com/b','snippet':SNIP}]}
  self.assertEqual(f.links(a),[{'number':1,'url':'https://example.com/a'},{'number':4,'url':'https://example.com/b'}]);self.assertEqual(source_links053.verified(a),[])
  self.assertEqual(f.links({**a,'scope':'research'}),[])
 def test_stale(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(Path(d)/'m.sqlite');s=gui.State(Workspace(Path(d)),m,NoModel())
   result={'query':'https://example.com/feed/','links':[{'label':'x','url':'https://example.com/a','snippet':SNIP}],'provider':'RSS','scope':'feed'}
   with patch('public_feed058.fetch',return_value=result):r=s.action('chat_send',{'text':'Przeczytaj RSS https://example.com/feed/'})
   self.assertEqual(r['history'][-1]['unread_feed_links'],[{'number':1,'url':'https://example.com/a'}]);self.assertNotIn('sources',r['history'][-1])
   r=s.action('chat_send',{'text':'Jaki dzień tygodnia 2026-12-30?'});self.assertFalse(any('unread_feed_links' in row for row in r['history']));m.db.close()
