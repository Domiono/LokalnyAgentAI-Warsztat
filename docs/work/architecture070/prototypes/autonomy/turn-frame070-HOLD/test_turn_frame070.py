"""Actual State, existing read providers, independent synthetic host decisions."""
import sys,pathlib,tempfile,os,json,hashlib,unittest,socket,subprocess
from unittest.mock import patch
ROOT=pathlib.Path(__file__).resolve().parents[2];BASE=ROOT/'candidate70-next7'
sys.path[:0]=[str(BASE/'bob-python'),str(BASE/'qa-work'),str(BASE/'bob-python/tests')]
from fixtures070 import setup,READ,CRIT
import agent,gui,snapshot070,goal_contract068 as c
from read_pilot070 import ReadPilot,Hold
from read_pilot_gui070 import typed
from turn_frame070 import TurnFrame,KEY
HERE=pathlib.Path(__file__).resolve().parent
assert hashlib.sha256((HERE/'blind.json').read_bytes()).hexdigest()=='f6b3af539769ee062bbfca77dced44ba051d3bdcaea35359d979e7b152e51984'
OLD=HERE.parent/'multiturn-bench070-HOLD/cases.json'
assert hashlib.sha256(OLD.read_bytes()).hexdigest()=='537d07072ccf38eb4dcafa1f8e120c3330b5eb6e9a275b4ee1a4ffe875bcf53e'
class Harness:
 def __init__(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)/'project';self.root.mkdir()
  self.orig=setup(self.root);self.db=self.root.parent/'chat.sqlite';self.key=os.urandom(32);self.st=None;self.clock=1000;self.restart()
 def restart(self,key=None):
  if self.st:self.st.m.db.close()
  self.st=gui.State(agent.Workspace(self.root),agent.Memory(self.db),gui.PhotoOnlyModel(),network=False)
  self.p=ReadPilot(self.st,self.key if key is None else key,enabled=True,now=lambda:self.clock)
  self.f=TurnFrame(self.st,self.p,self.key if key is None else key,enabled=True,now=lambda:self.clock)
 def read(self,read=READ,crit=CRIT):
  spec,selected=typed(self.st,read,crit);x=self.p.prepare(read,crit,spec,selected,spec,explicit_event=True)
  return self.p.select(x['token'],explicit_selection=True)
 def context(self,kind):
  if kind=='signed':
   r=self.read();assert r['status']=='verified'
  elif kind=='interrupted':self.st.action('chat_send',{'text':'Ułóż krótkie opowiadanie o leśnej polanie.'})
  elif kind=='unsigned':self.st.action('chat_send',{'text':'Sprawdź strukturę CSV w pliku Tabela.csv'})
  elif kind=='orphan':self.st.chat.add('user','Ułóż krótkie zaproszenie na spacer.')
 def close(self):
  self.st.m.db.close();assert {p.name:p.read_bytes() for p in self.root.iterdir()}==self.orig
  self.temp.cleanup()
def no_io():
 # Real provider exact byte path instrumented. No outbound socket allowed.
 return patch.multiple(snapshot070,permitted=lambda *a,**k:(_ for _ in ()).throw(AssertionError('unexpected source read')))
class Tests(unittest.TestCase):
 def test_blind(self):
  for row in json.loads((HERE/'blind.json').read_text()):
   with self.subTest(id=row['id']):
    h=Harness()
    try:
     h.context(row['context']);before=h.st.chat.history()
     with no_io(),patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.socket.connect',side_effect=AssertionError('network')):
      x=h.f.offer(row['text'],explicit_event=True)
      if row['expect']=='held':
       with self.assertRaises(Hold):h.f.choose(x['token'],row['text'],row['choice'],explicit_choice=True)
      else:
       out=h.f.choose(x['token'],row['text'],row['choice'],explicit_choice=True)
       self.assertEqual(out['status'],row['expect']);self.assertFalse(out['performed']);self.assertFalse(out['network']);self.assertFalse(out['source_read'])
       if out['status']=='historical_evidence':self.assertIn('nie sprawdzałem go ponownie',out['answer'])
       if out['status']=='new_draft':self.assertEqual(out['draft'],row['text'])
       if out['status']=='retry_draft':self.assertEqual(out['draft'],before[0]['content'])
       with self.assertRaises(Hold):h.f.choose(x['token'],row['text'],row['choice'],explicit_choice=True)
      self.assertEqual(h.st.chat.history(),before);self.assertEqual(len(h.st.proposals()),0)
    finally:h.close()
 def test_regression_16(self):
  # Run all original first turns on real State, do not retrofit expectations
  # or treat old unsigned legacy anchor as authentic receipt.
  for row in json.loads(OLD.read_text()):
   with self.subTest(id=row['id']):
    h=Harness()
    try:
     h.st.action('chat_send',{'text':row['prior']})
     before=h.st.chat.history();q=row['turn']
     with no_io(),patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.socket.connect',side_effect=AssertionError('network')):
      try:x=h.f.offer(q,explicit_event=True)
      except Hold:
       self.assertEqual(row['expected']['intent'],'hold');continue
      # Host explicitly chooses new goal only for pre-labelled independent
      # cases. Others are held/cancelled, not model or automatic determination.
      if row['expected']['intent']=='new':
       out=h.f.choose(x['token'],q,'new',explicit_choice=True);self.assertEqual(out['draft'],q)
      else:
       self.assertNotIn('continue',[v['id'] for v in x['choices']])
       out=h.f.choose(x['token'],q,'cancel',explicit_choice=True)
      self.assertFalse(out['performed']);self.assertFalse(out['source_read'])
      self.assertEqual(h.st.chat.history(),before)
    finally:h.close()
 def test_actual_new_read(self):
  h=Harness()
  try:
   h.context('interrupted');q=READ
   old=snapshot070.permitted;calls=[]
   def permitted(*a,**k):calls.append(a[1]);return old(*a,**k)
   with patch.object(snapshot070,'permitted',side_effect=permitted),patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.socket.connect',side_effect=AssertionError('network')):
    x=h.f.offer(q,explicit_event=True);h.f.choose(x['token'],q,'new',explicit_choice=True)
    spec,selected=typed(h.st,q,CRIT)
    z=h.f.prepare_read(x['token'],q,CRIT,spec,selected,spec,explicit_event=True)
    self.assertEqual(calls,[]);self.assertFalse(z['source_read'])
    with self.assertRaises(Hold):h.f.prepare_read(x['token'],q,CRIT,spec,selected,spec,explicit_event=True)
    with self.assertRaises(Hold):h.p.select(z['token'])
    self.assertEqual(calls,[])
    r=h.p.select(z['token'],explicit_selection=True);self.assertEqual(r['status'],'verified');self.assertEqual(r['verified_count'],6)
    self.assertEqual(set(calls),set(selected));self.assertEqual(len(calls),6)
   self.assertEqual(h.p.verified_receipt(explicit_event=True)['receipt_sha'],r['receipt_sha'])
  finally:h.close()
 def test_restart_auth_current_and_stale(self):
  h=Harness()
  try:
   h.context('signed');q='Wracamy do wyników';x=h.f.offer(q,explicit_event=True)
   h.restart()
   with no_io():
    self.assertEqual(h.f.restore(q,explicit_event=True),x)
    with self.assertRaises(Hold):h.f.restore(q+' inny',explicit_event=True)
    r=h.f.choose(x['token'],q,'continue',explicit_choice=True);self.assertEqual(r['status'],'historical_evidence')
   h.restart()
   with self.assertRaises(Hold):h.f.restore(q,explicit_event=True)
   y=h.f.offer(q,explicit_event=True);h.restart(os.urandom(32))
   with self.assertRaises(ValueError):h.f.restore(q,explicit_event=True)
   h.restart()
   with h.st.chat.db:h.st.chat.db.execute("UPDATE chat_options SET value=replace(value,'offered','consumed') WHERE name=?",(KEY,))
   with self.assertRaises(ValueError):h.f.restore(q,explicit_event=True)
  finally:h.close()
 def test_new_turn_and_receipt_forgery(self):
  h=Harness()
  try:
   h.context('signed');q='Pokaż wynik';x=h.f.offer(q,explicit_event=True)
   h.st.action('chat_send',{'text':'Co potrafisz?'})
   with self.assertRaises(Hold):h.f.choose(x['token'],q,'continue',explicit_choice=True)
   h.read();y=h.f.offer(q,explicit_event=True)
   with h.st.chat.db:h.st.chat.db.execute("UPDATE chat_messages SET content='nieprawdziwy wynik' WHERE id=(SELECT MAX(id) FROM chat_messages)")
   with self.assertRaises(Hold):h.f.choose(y['token'],q,'continue',explicit_choice=True)
  finally:h.close()
 def test_featureoff_expiry_and_concurrent_offer(self):
  h=Harness()
  try:
   self.assertRaises(Hold,TurnFrame(h.st,h.p).offer,'nowe',explicit_event=True)
   q='nowe zadanie';x=h.f.offer(q,explicit_event=True);y=h.f.offer(q,explicit_event=True)
   with self.assertRaises(Hold):h.f.choose(x['token'],q,'new',explicit_choice=True)
   h.clock+=301
   with self.assertRaises(Hold):h.f.choose(y['token'],q,'new',explicit_choice=True)
  finally:h.close()
 def test_actual_process_exit_consumed(self):
  h=Harness()
  try:
   h.context('signed');q='Wróćmy do potwierdzonego pomiaru';x=h.f.offer(q,explicit_event=True)
   h.st.m.db.close();h.st=None
   child=r'''import sys,os,pathlib
from unittest.mock import patch
import agent,gui,snapshot070
from read_pilot070 import ReadPilot
from turn_frame070 import TurnFrame
st=gui.State(agent.Workspace(pathlib.Path(sys.argv[1])),agent.Memory(pathlib.Path(sys.argv[2])),gui.PhotoOnlyModel(),network=False)
key=sys.stdin.buffer.read(32)
p=ReadPilot(st,key,enabled=True,now=lambda:1000);f=TurnFrame(st,p,key,enabled=True,now=lambda:1000)
with patch.object(snapshot070,'permitted',side_effect=AssertionError('unexpected source read')),patch('socket.getaddrinfo',side_effect=AssertionError('network')),patch('socket.socket.connect',side_effect=AssertionError('network')):
 x=f.restore(sys.argv[3],explicit_event=True);assert x['token']==sys.argv[4]
 r=f.choose(x['token'],sys.argv[3],'continue',explicit_choice=True);assert r['status']=='historical_evidence'
os._exit(73)
'''
   env={**os.environ,'PYTHONPATH':os.pathsep.join(map(str,[HERE,BASE/'bob-python',BASE/'qa-work'])),'PYTHONDONTWRITEBYTECODE':'1'}
   proc=subprocess.run([sys.executable,'-c',child,str(h.root),str(h.db),q,x['token']],input=h.key,capture_output=True,env=env,timeout=20)
   self.assertEqual(proc.returncode,73,proc.stderr.decode())
   h.restart()
   with self.assertRaises(Hold):h.f.restore(q,explicit_event=True)
   with self.assertRaises(Hold):h.f.choose(x['token'],q,'continue',explicit_choice=True)
  finally:h.close()
 def test_historical_source_drift_and_cancel_revocation(self):
  h=Harness()
  try:
   h.context('signed');q='Czy to jest nadal aktualne?';x=h.f.offer(q,explicit_event=True)
   target=h.root/'Tabela.csv';old=target.read_bytes();target.write_bytes(old+b'C,3\n')
   try:
    with no_io(),patch('socket.getaddrinfo',side_effect=AssertionError('network')):
     r=h.f.choose(x['token'],q,'continue',explicit_choice=True)
     self.assertIn('nie sprawdzałem go ponownie',r['answer']);self.assertFalse(r['source_read'])
   finally:target.write_bytes(old)
   # Explicit cancellation revokes active read approval, not just transient event.
   x=h.f.offer('kończymy',explicit_event=True);h.f.choose(x['token'],'kończymy','cancel',explicit_choice=True)
   h.restart()
   self.assertEqual(h.p.status(explicit_event=True)['status'],'inactive')
   with self.assertRaises(Hold):h.p.resume(explicit_resume=True)
  finally:h.close()
 def test_atomic_new_restart(self):
  h=Harness()
  try:
   h.context('signed');q=READ;x=h.f.offer(q,explicit_event=True)
   h.f.choose(x['token'],q,'new',explicit_choice=True)
   h.restart()
   self.assertEqual(h.p.status(explicit_event=True)['status'],'inactive')
   with self.assertRaises(Hold):h.p.resume(explicit_resume=True)
   r=h.f.restore(q,explicit_event=True);self.assertEqual(r['status'],'new_selected')
   with no_io():
    spec,selected=typed(h.st,q,CRIT)
    z=h.f.prepare_read(r['token'],q,CRIT,spec,selected,spec,explicit_event=True)
    self.assertFalse(z['source_read'])
   out=h.p.select(z['token'],explicit_selection=True);self.assertEqual(out['status'],'verified')
   self.assertEqual(len(h.st.chat.history()),4)
  finally:h.close()
 def test_actual_program_source_receipt(self):
  from program_pilot070 import ProgramPilot070
  import flow_program070 as program
  from flow_program_fixture070 import TRIP
  h=Harness()
  try:
   pk=os.urandom(32);owner=ProgramPilot070(h.st,pk,enabled=True)
   q='Przygotuj program do kosztów wyjazdu.'
   a=owner.prepare(q,TRIP,explicit_event=True);r=owner.select(a['token'],TRIP,explicit_selection=True)
   k=owner.keep(r['token'],r['source_sha'],explicit_keep=True)
   self.assertEqual(k['status'],'source_ready')
   h.restart();owner=ProgramPilot070(h.st,pk,enabled=True)
   frame=TurnFrame(h.st,h.p,h.key,enabled=True,now=lambda:h.clock,program_owner=owner)
   q='Wracamy do tego programu';x=frame.offer(q,explicit_event=True)
   self.assertEqual(x['binding'],'signed_local_program')
   with no_io(),patch.object(program,'build_archive',side_effect=AssertionError('unexpected build')),patch('socket.getaddrinfo',side_effect=AssertionError('network')):
    v=frame.choose(x['token'],q,'continue',explicit_choice=True);self.assertEqual(v['source_sha'],r['source_sha']);self.assertIn('nie budowałem ani nie uruchamiałem',v['answer'])
    x=frame.offer(q,explicit_event=True)
    with h.st.chat.db:h.st.chat.db.execute("UPDATE chat_messages SET content='Zbudowano APK' WHERE id=?",(k['id'],))
    with self.assertRaises(Hold):frame.choose(x['token'],q,'continue',explicit_choice=True)
   self.assertEqual(len(h.st.proposals()),0)
  finally:h.close()
if __name__=='__main__':unittest.main(verbosity=2)
