import unittest,tempfile
from unittest.mock import patch
from research_numbers_fixture066 import *
import research,web_search,research_numbers066 as n
class Numbers066(unittest.TestCase):
 def test_exact_tokens(self):
  for q,bad in [('Silnik Theta 3.12','Silnik Theta 3.12.1'),('RAM 4 GB','RAM 14 GB'),('RAM 4 GB','RAM 4 GB/s'),('RAM 4 GB','RAM -4 GB'),('RAM 4 GB','4 aplikacje wymagają 8 GB RAM'),('zdarzenie 2026-03-04','zdarzenie 2026-04-03'),('urządzenie X25','urządzenie X250')]:
   with self.subTest(q=q,bad=bad):
    self.assertFalse(n.permits(bad,n.constraints(q)));self.assertTrue(n.permits(q,n.constraints(q)))
  self.assertTrue(n.permits('RAM 4GB',n.constraints('RAM 4 GB')))
 def test_actual_evidence(self):
  events=[];urlcalls=[]
  def r(u):urlcalls.append(u);return read(u)
  text,links,anchors=research.run(Q,QUERY,search=search,reader=r,preview=events.append,prefer_full=True)
  self.assertEqual(urlcalls,URLS);self.assertEqual(links,SELECTED);self.assertEqual(len(anchors),1);self.assertIn(EXPECTED,text);self.assertNotIn('UNVERIFIED',text)
  self.assertTrue(all('pominięto' in x['text'] and '[S' not in x['text'] for x in events[:3]));self.assertIn('[S1]',events[-1]['text'])
 def test_context_no_exact(self):
  text,links,_=research.run(Q,QUERY,search=lambda q:{'links':[{'url':u} for u in URLS[:3]]},reader=read,prefer_full=True)
  self.assertEqual(links,[]);self.assertIn(EXPECTED,text);self.assertIn('Nie potwierdzam odpowiedzi',text)
 def test_actual_dispatch(self):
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
