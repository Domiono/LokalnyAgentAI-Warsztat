"""Actual State and real localhost authenticated HTTP; synthetic data only."""
import os,sys,pathlib,tempfile,unittest,socket
from unittest.mock import patch
from fixtures070 import setup,READ,CRIT
import gui,agent,snapshot070,turn_frame_gui070
from read_pilot_gui070 import execute
from test_gui_browser070 import server,stop,api
from test_gui_http070 import stream
class T(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)/'project';self.root.mkdir();self.orig=setup(self.root);self.db=self.root.parent/'chat.sqlite';self.key=os.urandom(32)
  self.st=gui.State(agent.Workspace(self.root),agent.Memory(self.db),gui.PhotoOnlyModel(),network=False);self.st._pilot070_host_key_provider=lambda explicit,retained:self.key
 def tearDown(self):
  self.st.m.db.close();self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},self.orig);self.temp.cleanup()
 def a(self,name,data=None):return self.st.action(name,data or {})
 def send(self,q):return self.a('chat_send',{'text':q})
 def enable(self):
  self.a('pilot070_read_enable',{'confirmation':True});self.a('turn070_enable',{'confirmation':True})
 def choose(self,r,q,c):
  return self.a('turn070_choose',{'token':r['frame']['token'],'draft':q,'choice':c,'confirmation':True})['frame_choice']
 def test_default_off_and_unbound(self):
  self.assertFalse(self.a('turn070_status')['enabled'])
  with self.assertRaises(ValueError):self.a('turn070_enable',{'confirmation':True})
  self.send('Ułóż historyjkę o moście.')
  r=self.send('Rozwiń to proszę.');self.assertNotIn('frame',r);self.assertEqual(self.st.chat.last_anchor()['kind'],'interrupted_generation')
  self.enable()
  self.send('Ułóż krótką opowieść o lesie.')
  before=self.st.chat.history()
  q='Rozwiń to proszę.'
  with patch.object(snapshot070,'permitted',side_effect=AssertionError('unexpected source read')),patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.socket.connect',side_effect=AssertionError('network')):
   r=self.send(q);self.assertEqual(r['frame_draft'],q);self.assertEqual([x['id'] for x in r['frame']['choices']],['new','retry','cancel'])
   self.assertEqual(self.st.chat.history(),before)
   out=self.choose(r,q,'retry');self.assertEqual(out['draft'],'Ułóż krótką opowieść o lesie.');self.assertFalse(out['performed'])
   with self.assertRaises(ValueError):self.choose(r,q,'retry')
   self.assertEqual(self.st.chat.history(),before)
   # Explicit unrelated local operation still works under the feature.
  out=self.send('Sprawdź strukturę CSV w pliku Tabela.csv');self.assertIn('rekordy danych 2',out['answer'])
 def test_signed_receipt_and_cancel(self):
  self.enable();p=self.a('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})
  r=execute(self.st,{'op':'select','token':p['token'],'confirmation':True},lambda _:None,lambda:False)
  self.assertEqual(r['status'],'verified')
  q='Co z tego wynika?';before=self.st.chat.history()
  with patch.object(snapshot070,'permitted',side_effect=AssertionError('unexpected source read')),patch('socket.getaddrinfo',side_effect=AssertionError('network')):
   f=self.send(q);self.assertEqual([x['id'] for x in f['frame']['choices']],['new','continue','cancel'])
   v=self.choose(f,q,'continue');self.assertEqual(v['receipt_sha'],r['receipt_sha']);self.assertIn('nie sprawdzałem go ponownie',v['answer']);self.assertEqual(self.st.chat.history(),before)
   f=self.send(q);self.choose(f,q,'cancel');self.assertEqual(self.a('pilot070_read_progress')['status'],'inactive')
 def test_new_and_clear_stale(self):
  self.enable();self.send('Ułóż wiersz o wietrze.')
  q='Dopisz do tego zakończenie.';r=self.send(q)
  with self.assertRaises(ValueError):self.a('turn070_choose',{'token':r['frame']['token'],'draft':q,'choice':'new','confirmation':False})
  v=self.choose(r,q,'new');self.assertEqual(v['draft'],q)
  self.assertFalse(v['performed'])
  r=self.send(q);self.a('chat_clear')
  with self.assertRaises(ValueError):self.choose(r,q,'retry')
 def test_real_authenticated_http(self):
  self.st.m.db.close()
  p,url=server(self.root,self.db,self.key)
  try:
   self.assertEqual(api(url,'turn070_status',{},False)[0],403)
   self.assertEqual(api(url,'turn070_enable',{'confirmation':True})[0],400)
   self.assertEqual(api(url,'pilot070_read_enable',{'confirmation':True})[0],200)
   self.assertEqual(api(url,'turn070_enable',{'confirmation':True})[0],200)
   code,preview=api(url,'pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});self.assertEqual(code,200)
   rows=stream(url,{'op':'select','token':preview['token'],'confirmation':True})
   self.assertEqual(rows[-1]['result']['status'],'verified')
   q='Co z tego wynika?';code,r=api(url,'chat_send',{'text':q});self.assertEqual(code,200)
   self.assertEqual(r['frame']['binding'],'signed_local_read')
   code,v=api(url,'turn070_choose',{'token':r['frame']['token'],'draft':q,'choice':'continue','confirmation':True});self.assertEqual(code,200)
   self.assertIn('nie sprawdzałem go ponownie',v['frame_choice']['answer'])
   self.assertEqual(api(url,'turn070_choose',{'token':r['frame']['token'],'draft':q,'choice':'continue','confirmation':True})[0],400)
   print('PASS actual authenticated HTTP scope, no authority before enable and exact one-use challenge')
  finally:
   stop(p)
   self.st=gui.State(agent.Workspace(self.root),agent.Memory(self.db),gui.PhotoOnlyModel(),network=False)
 def test_existing_public_review_survives_question_and_bound_read_cancel(self):
  import public_pilot_gui070 as public
  self.enable()
  p=self.a('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})
  r=execute(self.st,{'op':'select','token':p['token'],'confirmation':True},lambda _:None,lambda:False)
  self.assertEqual(r['status'],'verified')
  other_key=os.urandom(32);self.st._public070_host_key_provider=lambda explicit,retained:other_key
  self.a('pilot070_public_enable',{'confirmation':True})
  x=self.a('pilot070_public_prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira','phrase':'Masa Lira','measure_before':'','measure_unit':'','measure_after':''})
  self.assertFalse(x['network_started']);before=self.st.chat.history()
  with patch('socket.getaddrinfo',side_effect=AssertionError('unexpected network')),patch('socket.socket.connect',side_effect=AssertionError('unexpected network')):
   q='Co z tego wynika?';f=self.send(q);self.assertEqual(f['frame']['binding'],'signed_local_read');self.assertEqual(self.st.chat.history(),before)
   self.assertEqual(public.get(self.st).review.token,x['token'])
   v=self.choose(f,q,'continue');self.assertEqual(v['receipt_sha'],r['receipt_sha']);self.assertFalse(v['performed'])
   f=self.send(q);self.choose(f,q,'cancel')
   self.assertEqual(public.get(self.st).review.token,x['token'])
   self.assertEqual(self.a('pilot070_read_progress')['status'],'inactive')
   self.assertEqual(self.a('pilot070_public_discard',{'token':x['token'],'confirmation':True})['status'],'review_discarded')
 def test_old_frame_cannot_cancel_new_public_program_or_read_owner(self):
  import public_pilot_gui070 as public,program_pilot_gui070 as program
  from test_program_pilot_ui070 import FORM,GOAL
  self.enable();self.st._public070_host_key_provider=lambda *x:self.key;self.st._program070_host_key_provider=lambda *x:self.key
  self.a('pilot070_public_enable',{'confirmation':True});self.a('pilot070_program_enable',{'confirmation':True})
  self.send('Ułóż historyjkę o moście.')
  q='Rozwiń to proszę.';f=self.send(q);before=self.st.chat.history()
  x=self.a('pilot070_public_prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira','phrase':'Masa Lira','measure_before':'','measure_unit':'','measure_after':''})
  self.assertEqual(self.st.chat.history(),before)
  with self.assertRaises(ValueError):self.choose(f,q,'cancel')
  self.assertEqual(public.get(self.st).review.token,x['token'])
  f=self.send(q)
  p=self.a('pilot070_program_manual',{'objective':GOAL,'form':FORM})
  with self.assertRaises(ValueError):self.choose(f,q,'cancel')
  self.assertEqual(program.pilot(self.st).pending[2],p['token'])
  self.send('Ułóż historyjkę o moście.');f=self.send(q);read_plan=self.a('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})
  with self.assertRaises(ValueError):self.choose(f,q,'cancel')
  self.assertEqual(self.st.chat._read_pilot070.pending[0],read_plan['token'])
  self.assertEqual(execute(self.st,{'op':'select','token':read_plan['token'],'confirmation':True},lambda _:None,lambda:False)['status'],'verified')
 def test_unbound_question_and_cancel_preserve_same_history_public_review(self):
  import public_pilot_gui070 as public
  self.enable();self.st._public070_host_key_provider=lambda *x:self.key;self.a('pilot070_public_enable',{'confirmation':True})
  self.send('Sprawdź strukturę CSV w pliku Tabela.csv')
  before=self.st.chat.history()
  x=self.a('pilot070_public_prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira','phrase':'Masa Lira','measure_before':'','measure_unit':'','measure_after':''})
  q='Co z tego wynika?'
  with patch('socket.getaddrinfo',side_effect=AssertionError('unexpected network')):
   f=self.send(q);self.assertEqual(f['frame']['binding'],'unbound')
   self.choose(f,q,'cancel')
  self.assertEqual(public.get(self.st).review.token,x['token'])
  self.assertEqual(self.st.chat.history(),before)
 def test_pending_program_and_read_are_not_interrupted_drafts(self):
  from test_program_pilot_ui070 import FORM,GOAL
  import program_pilot_gui070 as program
  self.enable();self.st._program070_host_key_provider=lambda *x:self.key
  self.a('pilot070_program_enable',{'confirmation':True})
  p=self.a('pilot070_program_manual',{'objective':GOAL,'form':FORM})
  before=self.st.chat.history()
  f=self.send('Rozwiń to proszę.');self.assertNotIn('frame',f);self.assertEqual(f['frame_notice'],turn_frame_gui070.PENDING_NOTICE);self.assertEqual(self.st.chat.history(),before)
  q=self.a('pilot070_program_select',{'token':p['token'],'graph_sha':p['graph_sha'],'confirmation':True})
  self.assertEqual(q['status'],'awaiting_approval')
  p=self.a('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});before=self.st.chat.history()
  f=self.send('Co z tego wynika?');self.assertEqual(f['frame_notice'],turn_frame_gui070.PENDING_NOTICE)
  self.assertEqual(self.st.chat.history(),before)
  self.assertEqual(execute(self.st,{'op':'select','token':p['token'],'confirmation':True},lambda _:None,lambda:False)['status'],'verified')
 def test_actual_durable_orphan_priority_with_frame_enabled(self):
  import artifact_receipt068 as receipt,derived_goal068 as derived
  from test_derived_goal068 import RAW,Q
  # The actual original copy is deliberately preserved, including its bytes.
  self.enable();(self.root/'grafika.png').write_bytes(RAW)
  with patch.object(receipt,'verify',side_effect=SystemExit('after real publication')):
   with self.assertRaises(SystemExit):self.send(Q)
  self.assertEqual(self.st.chat.history()[-1]['role'],'user')
  self.orig['grafika.png']=RAW;self.orig['mini.png']=(self.root/'mini.png').read_bytes()
  with patch.object(derived,'publish',side_effect=AssertionError('no replay')):
   r=self.send('Sprawdź zapis kopii')
  self.assertNotIn('frame',r);self.assertIn('Sprawdziłem istniejącą kopię mini.png',r['answer'])
  self.assertEqual(receipt.load(receipt.ChatStore(self.st.chat))['phase'],'verified')
if __name__=='__main__':unittest.main(verbosity=2)
