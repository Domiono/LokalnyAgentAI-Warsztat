import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import gui,public_feed058 as t
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Feed(unittest.TestCase):
 def test_parse(self):
  raw=b'<rss version="2.0"><channel><title>Test</title><item><title>A</title><link>https://example.org/a</link><pubDate>Wed, 30 Dec 2026 05:05:00 +0000</pubDate><description>secret body</description></item><item><title>Held</title><link>http://localhost/b</link></item><item><title>Duplicate</title><link>https://example.org/a</link></item></channel></rss>'
  r=t.parse(raw,'https://example.org/feed');self.assertEqual(len(r['links']),1);self.assertEqual(r['links'][0]['label'],'A');self.assertIn('2026-12-30T05:05:00+00:00',r['links'][0]['snippet']);self.assertNotIn('secret body',str(r))
  atom=b'<feed xmlns="http://www.w3.org/2005/Atom"><title>Atom test</title><entry><link rel="self" href="https://example.org/feed"/><link rel="alternate" href="/story"/><title>B</title><updated>2026-12-30T06:00:00Z</updated></entry></feed>'
  r=t.parse(atom,'https://example.org/feed');self.assertEqual(r['links'][0]['url'],'https://example.org/story')
  for bad in [b'<!DOCTYPE rss [<!ENTITY x SYSTEM "file:///etc/passwd">]>'+raw,b'<html/>',b'\0'+raw]:
   with self.assertRaises((ValueError,t.ET.ParseError)):t.parse(bad,'https://example.org/feed')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   r={'query':'https://example.org/feed','links':[{'label':'Test','url':'https://example.org/a','snippet':'Tylko metadane'}],'provider':'RSS — publiczny kanał Test'}
   with patch.object(t,'fetch',return_value=r) as mock:
    self.assertIn('RSS — publiczny kanał',s.action('chat_send',{'text':'Przeczytaj RSS https://example.org/feed'})['answer']);mock.assert_called_once_with('https://example.org/feed')
   m.db.close()
