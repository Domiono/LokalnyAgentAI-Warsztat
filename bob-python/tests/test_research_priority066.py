import unittest,tempfile
from unittest.mock import patch
from research_priority_fixture066 import *
import research,web_search,research_recovery065
class Priority066(unittest.TestCase):
 def test_partial_does_not_consume_slots(self):
  events=[];reads=[]
  def r(u):reads.append(u);return read(u)
  text,links,anchors=research.run(Q,QUERY,search=search,reader=r,preview=events.append,prefer_full=True)
  self.assertEqual(reads,URLS);self.assertEqual(links,SELECTED);self.assertIn(EXPECTED,text)
  self.assertEqual([x['url'] for x in anchors],links);self.assertNotIn('UNVERIFIED',text)
  self.assertTrue(all('częściowy kandydat' in x['text'] and '[S' not in x['text'] for x in events[:3]))
  self.assertIn('[S1]',events[3]['text']);self.assertIn('[S2]',events[4]['text'])
  self.assertIn('Częściowe źródła [S3]',text);self.assertNotIn(URLS[2],text)
 def test_only_partial_and_no_evidence(self):
  limited=lambda q:{'links':[{'url':u} for u in URLS[:3]]}
  text,links,_=research.run(Q,QUERY,search=limited,reader=read,prefer_full=True)
  self.assertIn('Pierwszeństwo pełnych dopasowań: 0',text);self.assertEqual(len(links),3)
  text,links,_=research.run(Q,QUERY,search=limited,reader=lambda u:public_web.extract(('<title>'+QUERY+'</title><p>Unrelated text from the source with no relevant information.</p>').encode(),u),prefer_full=True)
  self.assertEqual(links,[]);self.assertIn('Nie potwierdzam odpowiedzi',text)
 def test_public_dispatch(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(':memory:');state=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,'search',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
    result=state.action('chat_send',{'text':Q});self.assertIn(EXPECTED,result['answer']);self.assertEqual(result['history'][-1]['sources'],SELECTED)
    self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
   mem.db.close()
