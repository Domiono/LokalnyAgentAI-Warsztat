"""Existing actual signed ReadPilot UI State actions, exact locked synthetic criteria."""
import pathlib,tempfile,json,os,unittest,hashlib
from unittest.mock import patch
import gui,agent,read_pilot_gui070 as rp
if os.name=="nt":import snapshot_windows070 as snapshot070
else:import snapshot070
from read_pilot070 import Hold
from fixtures070 import files,READ,CRIT
from test_native_methods_windows070 import png,wav
D=pathlib.Path(__file__).parent
raw=(D/'locked.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='c0a337d6ce15c31d2e0efa7e90993084eba4c1d18dd8e5632d2f8cc4b3dbdb23'
CASES=json.loads(raw)
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();p=pathlib.Path(self.tmp.name);self.root=p/'project';self.root.mkdir();self.original={**files(),'Glos.wav':wav(8000,1),'Echo.wav':wav(22050,2),'Plakat.png':png(400,220),'Miniatura.png':png(96,160),'Raport.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n','Ustawienia.json':b'{"n":1}'}
  for n,b in self.original.items():(self.root/n).write_bytes(b)
  self.key=os.urandom(32);self.db=p/'h.sqlite';self.state=None;self.open()
 def open(self):
  if self.state:self.state.m.db.close()
  self.state=gui.State(agent.Workspace(self.root),agent.Memory(self.db),gui.PhotoOnlyModel(),network=False);self.state._pilot070_host_key_provider=lambda explicit,retained:self.key
 def tearDown(self):
  self.state.m.db.close();self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},self.original);self.tmp.cleanup()
 def a(self,name,data=None):return self.state.action(name,data or {})
 def prepare(self,body):return self.a('pilot070_read_prepare_current',{'criteria_body':body})
 def run_token(self,t,cancelled=lambda:False,progress=lambda _:None):return rp.execute(self.state,{'op':'select','token':t,'confirmation':True},progress,cancelled)
 def criteria(self):
  r=rp.pilot(self.state).verified_receipt(explicit_event=True)
  return [s['result']['evidence']['criterion_met'] for s in r['result']['steps'] if 'criterion_met' in s['result']['evidence']]
 def test_locked(self):
  with self.assertRaises(Hold):self.prepare(CASES[0]['text'])
  self.a('pilot070_read_enable',{'confirmation':True})
  reads=[];actual=snapshot070.permitted
  def trace(root,path,*a,**kw):reads.append(path);return actual(root,path,*a,**kw)
  with patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.create_connection',side_effect=AssertionError('network')),patch.object(snapshot070,'permitted',trace):
   for c in CASES:
    reads.clear();before=self.state.chat.history()
    if c['expected'] is None:
     with self.assertRaises(ValueError):self.prepare(c['text'])
     self.assertEqual(self.state.chat.history(),before);self.assertEqual(reads,[]);continue
    p=self.prepare(c['text']);self.assertFalse(p['source_read']);self.assertEqual(reads,[])
    latest=rp.pilot(self.state).latest();self.assertEqual(latest[2],c['text']) # NOT duplicate text/user goal
    v=self.run_token(p['token']);self.assertEqual(v['status'],'verified');self.assertEqual(self.criteria(),c['expected']['criteria'])
    self.assertEqual(list(dict.fromkeys(reads)),c['expected']['sources'])
    self.assertEqual(len([s for s in rp.pilot(self.state).verified_receipt(explicit_event=True)['plan']['contract']['steps'] if s['tool']!='inspect_receipt']),c['expected']['reads'])
    self.assertEqual(rp.pilot(self.state).load()[1]['binding_mode'],'fresh_criteria071')
    with self.assertRaises(Hold):self.run_token(p['token'])
   self.open();self.assertEqual(self.a('pilot070_read_progress')['status'],'verified')
  print('PASS 7 exact one-body signed read criteria, five held before snapshot/history, independent selection, replay rejected, restart verified')
 def test_pause_resume_and_legacy(self):
  self.a('pilot070_read_enable',{'confirmation':True})
  p=self.prepare(CASES[3]['text']);stop=[False]
  v=self.run_token(p['token'],lambda:stop[0],lambda event:stop.__setitem__(0,True) if event['event']=='verified' else None)
  self.assertEqual(v['status'],'paused')
  self.open();self.assertEqual(self.a('pilot070_read_progress')['status'],'paused')
  v=rp.execute(self.state,{'op':'resume','confirmation':True},lambda _:None,lambda:False)
  self.assertEqual(v['status'],'verified');self.assertEqual(self.criteria(),CASES[3]['expected']['criteria'])
  before=self.state.chat.history()
  self.open();self.assertEqual(self.a('pilot070_read_progress')['status'],'verified');self.assertEqual(before,self.state.chat.history())
  p=self.a('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});self.assertEqual(self.run_token(p['token'])['status'],'verified')
  row=rp.pilot(self.state).load()[1];self.assertNotIn('binding_mode',row);self.open();self.assertEqual(self.a('pilot070_read_progress')['status'],'verified')
  print('PASS fresh pause/reopen/resume, exact one publication, legacy signed row and restart unchanged')
 def test_binding_guard(self):
  self.a('pilot070_read_enable',{'confirmation':True})
  q=CASES[0]['text'];p=self.prepare(q)
  with self.assertRaises(ValueError):self.run_token(p['token']+'x')
  with self.assertRaises(ValueError):self.run_token(p['token'])
  p=self.prepare(q)
  self.state.chat.db.execute("UPDATE chat_messages SET content=? WHERE id=(SELECT MAX(id) FROM chat_messages)",(q+' i nadpisz Raport.csv',));self.state.chat.db.commit()
  with patch.object(snapshot070,'permitted',side_effect=AssertionError('unauthorized read')):
   with self.assertRaises(ValueError):self.run_token(p['token'])
if __name__=='__main__':unittest.main(verbosity=2)
