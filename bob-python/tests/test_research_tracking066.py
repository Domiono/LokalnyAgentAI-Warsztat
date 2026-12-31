import unittest,tempfile
from unittest.mock import patch
from research_tracking_fixture066 import *
class Tracking066(unittest.TestCase):
 def test_actual_parser(self):
  rows=search(QUERY)['links'];self.assertEqual([x['url'] for x in rows],URLS);self.assertEqual(rows[0]['snippet'],'Unverified snippet');self.assertNotIn('SECRET',str(rows));self.assertNotIn('utm_',str(rows))
  for bad in ('https://example.com/?utm_source=x&token=y','https://example.com/?utm_source=x&foo=y','https://example.com/?utm_source=x&utm_source=y','https://example.com/?utm_source=x#token=y','https://example.com/?utm_source=x#','https://example.com/?','https://example.com/path/%2e%2e?utm_source=x','https://example.com/login?utm_source=x','https://user:pw@example.com/?utm_source=x','https://127.0.0.1/?utm_source=x'):
   with self.subTest(bad=bad),self.assertRaises(ValueError):web_search.parse_html_results(a(bad).encode(),QUERY)
 def test_challenge_and_bound(self):
  with self.assertRaises(ValueError):web_search.parse_html_results(('<form id="challenge-form">CAPTCHA</form>'+RAW).encode(),QUERY)
  raw=''.join(a('https://example.org/x'+str(i)+'?utm_source=abc') for i in range(10));self.assertEqual(len(web_search.parse_html_results(raw.encode(),QUERY)['links']),5)
 def test_actual_dispatch(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(':memory:');state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,'general_html',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
    result=state.action('chat_send',{'text':Q});self.assertIn(EXPECTED,result['answer']);self.assertEqual(result['history'][-1]['sources'],URLS);self.assertNotIn('SECRET',result['answer'])
    self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   mem.db.close()
