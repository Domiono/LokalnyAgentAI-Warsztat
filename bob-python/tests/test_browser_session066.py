import unittest,tempfile
from unittest.mock import patch
from browser_session_fixture066 import *
import web_search
class BrowserSession066(unittest.TestCase):
 def test_actual_state(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(':memory:');state=gui.State(Workspace(td),mem,NoModel())
   def act(op,**data):return state.action('browser066',{'op':op,**data})
   with patch.object(public_web,'read_url',side_effect=read) as r,patch.object(web_search,'search',side_effect=search) as s:
    found=act('search',scope='web',query=QUERY);self.assertIsNone(found['entry']['visual']);self.assertEqual(found['entry']['links'][0]['url'],A)
    a=act('link',id=found['entry']['id'],index=1);self.assertEqual(a['entry']['address'],A);self.assertEqual([x['url'] for x in a['entry']['links']],[B,C]);self.assertEqual(a['entry']['visual'],A)
    self.assertEqual(act('link',id=found['entry']['id'],index=1)['entry']['address'],A);self.assertEqual(r.call_count,1)
    b=act('link',id=a['entry']['id'],index=1);self.assertEqual(b['entry']['address'],B)
    old=act('back',id=b['entry']['id']);self.assertEqual(old['entry']['address'],A);self.assertTrue(old['forward'])
    new=act('forward',id=old['entry']['id']);self.assertEqual(new['entry']['address'],B);self.assertIn('bez ponownego',new['message']);self.assertEqual(r.call_count,2)
    fail=act('link',id=new['entry']['id'],index=1);self.assertEqual(fail['entry']['address'],B);self.assertIn('HTTP 404',fail['message']);self.assertTrue(fail['back']);self.assertFalse(fail['forward'])
    old=act('back',id=new['entry']['id']);self.assertEqual(old['entry']['address'],A)
    c=act('link',id=old['entry']['id'],index=2);self.assertEqual(c['entry']['address'],C);self.assertFalse(c['forward'])
    shared=act('share',id=c['entry']['id']);self.assertIn(BODY_C,shared['chat']['answer']);self.assertEqual(state.chat.last_anchor()['url'],C);self.assertEqual([x.args[0] for x in r.call_args_list],URLS);self.assertEqual(s.call_count,1)
    self.assertEqual(act('open',address='https://127.0.0.1/')['entry']['address'],C);self.assertEqual(r.call_count,4)
   mem.db.close()
 def test_bound_and_failure(self):
  from browser_session066 import Browser066,CAP
  b=Browser066()
  with patch.object(public_web,'read_url',side_effect=lambda u:public_web.extract(b'<p>Fixture local body for navigation history test.</p>',u)):
   for i in range(CAP+4):b.action(None,{'op':'open','address':'https://example.org/p'+str(i)})
   self.assertEqual(len(b.back),CAP)
   for i in range(CAP):b.action(None,{'op':'back','id':b.current['id']})
   self.assertEqual(len(b.forward),CAP);self.assertFalse(b.back)
