"""Actual local CLI and signed challenge tests using real inferred advisory."""
import json,os,subprocess,sys,tempfile,unittest,threading
from pathlib import Path
from auth070 import Auth
from fixtures070 import state
from live_goal070 import Live,DOMAIN,ticket
from correction070 import DOMAIN as CORR_DOMAIN
from bridge070 import Bridge,DOMAIN as CH_DOMAIN,KEY
from controller070 import Store
from advisory070 import Advisor
from intent_data070 import HOLDOUT
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.advisor=Advisor()
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'project';self.root.mkdir();(self.root/'Stary.txt').write_bytes(b'alpha\nbeta\n');(self.root/'Nowy.txt').write_bytes(b'alpha\ngamma\n')
    self.db=str(Path(self.tmp.name)/'db.sqlite');self.keys=os.urandom(96);self.st,self.mem=state(self.root,self.db);self.live=Live(self.st.chat,Auth(self.keys[:32],DOMAIN));self.old,self.pid=self.live.start('Pokaż różnice tekstowe plików Stary.txt i Nowy.txt','wynik.txt')
    self.now=1000;self.ch=Auth(self.keys[32:64],CH_DOMAIN);self.co=Auth(self.keys[64:],CORR_DOMAIN);self.bridge=Bridge(self.live,self.ch,self.co,self.advisor,lambda:self.now)
 def tearDown(self):
    self.mem.db.close();self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},{'Stary.txt':b'alpha\nbeta\n','Nowy.txt':b'alpha\ngamma\n'});self.tmp.cleanup()
 def event(self,i,text):return {'id':i,'text':text}
 def test_real_advisory_false_cancel_never_changes_activity_without_choice(self):
    before=self.live.load()[0];wrong=[]
    for i,(expected,text) in enumerate(HOLDOUT):
      role=self.advisor.suggest(text)['role']
      if role=='cancel' and expected!='cancel':wrong.append(text)
      r=self.bridge.ingest_text(self.event('u'+str(i),text));self.assertEqual(r['kind'],'choice')
      self.assertEqual(self.live.load()[0],before)
      self.assertEqual({x['id'] for x in r['options']},{'cancel_output','keep_task'})
      if expected!='cancel':
       answer=self.bridge.choose(r['id'],'keep_task','choice'+str(i));self.assertEqual(answer['kind'],'kept');self.assertEqual(self.live.load()[0],before)
    self.assertGreater(len(wrong),0) # genuinely imperfect inferred role
    self.assertFalse(self.live.authorize_write(self.old,self.pid))
 def test_natural_choice_reduces_once_and_no_duplicate_confirmation(self):
    r=self.bridge.ingest_text(self.event('u1','Darujmy sobie plik, niech różnice pojawią się w rozmowie.'));answer=self.bridge.choose(r['id'],'cancel_output','u2')
    self.assertEqual(answer['kind'],'cancelled');self.assertIn('gamma',answer['text']);self.assertNotIn('choice',answer)
    self.assertEqual(self.live.load()[1]['generation'],2);self.assertIsNone(self.live.load()[1]['pending'])
    with self.assertRaises(ValueError):self.bridge.choose(r['id'],'cancel_output','u3')
 def test_explicit_control_no_confirmation_and_invalidates_old_choice(self):
    r=self.bridge.ingest_text(self.event('u1','Czy można coś zmienić?'));answer=self.bridge.direct_cancel(self.old,'control1');self.assertEqual(answer['kind'],'cancelled');self.assertIn('gamma',answer['text'])
    with self.assertRaises(ValueError):self.bridge.choose(r['id'],'cancel_output','u2')
 def test_stale_ingress_replay_and_mixed_escalation(self):
    a=self.bridge.ingest_text(self.event('u1','Anuluj zapis, ale wyślij dane mailem.'))
    b=self.bridge.ingest_text(self.event('u2','Nie zmieniaj planu.'))
    self.assertGreater(b['epoch'],a['epoch'])
    before=self.live.load()[0]
    with self.assertRaises(ValueError):self.bridge.choose(a['id'],'cancel_output','u3')
    with self.assertRaises(ValueError):self.bridge.choose(b['id'],'send_external','u3')
    self.assertEqual(before,self.live.load()[0])
    self.assertEqual(self.bridge.choose(b['id'],'keep_task','u4')['kind'],'kept')
    with self.assertRaises(ValueError):self.bridge.choose(b['id'],'cancel_output','u5')
 def test_expired_and_forged_challenge_hold(self):
    r=self.bridge.ingest_text(self.event('u1','Wystarczy porównanie tutaj.'));self.now+=121
    with self.assertRaises(ValueError):self.bridge.choose(r['id'],'cancel_output','u2')
    r=self.bridge.ingest_text(self.event('u3','Nie wiem co zrobić.'));store=Store(self.st.chat,self.ch,KEY);raw=store.load();env=json.loads(raw);env['payload']['ingress_id']='forged';self.assertTrue(store.cas(raw,json.dumps(env)))
    with self.assertRaises(ValueError):self.bridge.choose(r['id'],'cancel_output','u4')
    self.assertEqual(self.live.load()[1]['generation'],1)
 def test_late_advisory_after_newer_ingress_no_stale_prompt(self):
    ready=threading.Event();go=threading.Event();done=[];advisor=self.advisor
    class Slow:
      def suggest(self,text):
        ready.set();go.wait(5);return advisor.suggest(text)
    def old_worker():
      st,mem=state(self.root,self.db);live=Live(st.chat,Auth(self.keys[:32],DOMAIN));bridge=Bridge(live,self.ch,self.co,Slow(),lambda:self.now)
      try:done.append(bridge.ingest_text({'id':'old','text':'Darujmy sobie plik, niech różnice pojawią się w rozmowie.'}))
      finally:mem.db.close()
    thread=threading.Thread(target=old_worker);thread.start();self.assertTrue(ready.wait(5))
    latest=self.bridge.ingest_text(self.event('new','Nie zmieniaj planu.'))
    go.set();thread.join(5);self.assertEqual(done,[{'kind':'superseded'}])
    before=self.live.load()[0];self.assertEqual(self.bridge.choose(latest['id'],'keep_task','control')['kind'],'kept');self.assertEqual(self.live.load()[0],before)
 def test_actual_cli_process_and_restart_stale_choice(self):
    key=Path(self.tmp.name)/'host-test-keys';fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as f:f.write(self.keys)
    script=Path(__file__).with_name('cli070.py')
    def start():
      proc=subprocess.Popen([sys.executable,str(script),str(self.root),self.db,str(key)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
      ready=json.loads(proc.stdout.readline());self.assertEqual(ready['kind'],'ready');return proc
    def send(proc,row):
      proc.stdin.write(json.dumps(row,ensure_ascii=False)+'\n');proc.stdin.flush();return json.loads(proc.stdout.readline())
    def close(proc):
      proc.stdin.write('{"kind":"quit"}\n');proc.stdin.flush();out,err=proc.communicate(timeout=10);self.assertEqual(proc.returncode,0,err)
    proc=start()
    r=send(proc,{'kind':'text','id':'u1','text':'Odpuść plik. Nie zapisuj nic, wystarczy mi porównanie tutaj.'})
    self.assertEqual(r['kind'],'choice');self.assertIn('zapis',r['text'].lower());self.assertEqual(len(r['options']),2)
    result=send(proc,{'kind':'choice','challenge':r['id'],'choice':'cancel_output','id':'u2'});self.assertEqual(result['kind'],'cancelled');self.assertIn('gamma',result['text']);close(proc)
    proc=start();held=send(proc,{'kind':'choice','challenge':r['id'],'choice':'cancel_output','id':'u3'});self.assertEqual(held['kind'],'held');close(proc)
    print('PASS actual CLI visible choice → direct cancellation; process restart stale choice held')
if __name__=='__main__':unittest.main(verbosity=2)
