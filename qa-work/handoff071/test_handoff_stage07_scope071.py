"""Actual signed program handoff and newly mounted same-row web review ownership."""
import hashlib,os,tempfile,pathlib,unittest
from unittest.mock import patch
import gui,agent,program_handoff071 as handoff,program_backend071 as backend
from collection_advisory_cases071 import COL_TEXT,COL_FORM
from program_pilot_gui070 import pilot
from program_pilot070 import Hold
from browser_review_gui071 import ReviewSession
QUESTION='Ile wynosi limit pamięci narzędzia Boreal w MiB?'
FIELDS=[{'label':'Limit pamięci narzędzia Boreal','unit':'MiB'}]
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();p=pathlib.Path(self.tmp.name);self.root=p/'project';self.root.mkdir();(self.root/'original.txt').write_bytes(b'unchanged')
  self.s=gui.State(agent.Workspace(self.root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=False);key=os.urandom(32);self.s._program070_host_key_provider=lambda *x:key
  self.a('pilot070_program_enable',{'confirmation':True});prep=self.a('pilot070_program_manual',{'objective':COL_TEXT,'form':COL_FORM})
  r=self.a('pilot070_program_select',{'token':prep['token'],'graph_sha':prep['graph_sha'],'confirmation':True})
  kept=self.a('pilot070_program_keep',{'token':r['token'],'source_sha':r['source_sha'],'confirmation':True})
  self.mid=kept['id'];self.raw=pilot(self.s).saved_source(self.mid,explicit_event=True)
 def a(self,name,data):return self.s.action(name,data)
 def tearDown(self):
  self.s.m.db.close();self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},{'original.txt':b'unchanged'});self.tmp.cleanup()
 def select(self,offer):return handoff.select(self.s,{'token':offer['token'],'action':'download','confirmation':True})
 def test_actual_scope(self):
  with patch('socket.getaddrinfo',side_effect=AssertionError('no external')),patch('socket.create_connection',side_effect=AssertionError('no external')):
   card=self.a('chat_send',{'text':'Czy możesz przygotować apk?','network_ceiling071':'local_only'})
   self.assertEqual(card['network_ceiling071'],'local_only')
   old=card['program_handoff071'];before=self.s.chat.history()
   session=self.a('browser066',{'op':'review_enable','confirmation':True})['session']
   web=self.a('browser066',{'op':'review_typed_prepare','session':session,'question':QUESTION,'fields':FIELDS})
   self.assertIsInstance(self.s.browser066,ReviewSession);self.assertEqual(self.s.browser066.held_typed.token,web['token']);self.assertEqual(self.s.chat.history(),before)
   with self.assertRaises(Hold):self.select(old)
   self.assertEqual(self.s.browser066.held_typed.token,web['token']);self.assertFalse(self.s.browser066.held_typed.used)
   r=self.a('chat_send',{'text':'Przygotuj apk.','network_ceiling071':'local_only'});self.assertEqual(r['network_ceiling071'],'local_only')
   self.assertEqual(self.select(r['program_handoff071'])['archive'],self.raw)
   with self.assertRaises(ValueError):self.a('browser066',{'op':'review_typed_run','session':session,'token':web['token'],'plan_sha':web['plan_sha'],'confirmation':True})
   self.assertFalse(self.a('browser066',{'op':'review_status'})['enabled'])
  print('PASS stage07 actual web review same-row owner rejects old program card, preserves web preview, accepted new local handoff supersedes old public review; no network')
if __name__=='__main__':unittest.main(verbosity=2)
