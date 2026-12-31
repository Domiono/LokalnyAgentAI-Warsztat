"""Typed live-goal correction acceptance; no general language/model claim."""
import os,tempfile,unittest,threading,subprocess,sys,json
from pathlib import Path
from auth070 import Auth
from live_goal070 import Live,DOMAIN
from fixtures070 import state
from correction070 import HostCorrectionAuthority,DOMAIN as CORR_DOMAIN,ROLE,candidate,apply,text_sha
from blind_cases070 import POSITIVES,NEGATIVES
READ='Pokaż różnice tekstowe plików Stary.txt i Nowy.txt'
def setup(root):
    (root/'Stary.txt').write_bytes(b'alpha\nbeta\n');(root/'Nowy.txt').write_bytes(b'alpha\ngamma\n')
def host(event,accepted):
    # Test-only independently reviewed explicit user-host decision. The model
    # never controls this callback. No phrase matching in reducer.
    expected=(event['id'],text_sha(event))
    return HostCorrectionAuthority(Auth(os.urandom(32),CORR_DOMAIN),lambda e,t:ROLE if accepted and (e['id'],text_sha(e))==expected else None)
class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)/'project';self.root.mkdir();setup(self.root);self.db=str(Path(self.tmp.name)/'state.sqlite')
    self.key=os.urandom(32);self.st,self.mem=state(self.root,self.db);self.auth=Auth(self.key,DOMAIN);self.live=Live(self.st.chat,self.auth);self.old,self.pid=self.live.start(READ,'wynik.txt')
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def originals(self):
    self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},{'Stary.txt':b'alpha\nbeta\n','Nowy.txt':b'alpha\ngamma\n'})
 def test_blind_host_accepted_corrections_no_wording_dependency(self):
    # Fresh exact independent activity each phrase, no phrase aliases.
    for i,phrase in enumerate(POSITIVES):
      with self.subTest(i=i),tempfile.TemporaryDirectory() as d:
       root=Path(d);setup(root);st,mem=state(root);live=Live(st.chat,Auth(os.urandom(32),DOMAIN));old,pid=live.start(READ,'wynik.txt');before=live.load()[1]
       e={'id':'p'+str(i),'text':phrase};authority=host(e,True);issued=authority.issue(live,e,candidate());self.assertIsNotNone(issued)
       new,msg=apply(live,e,issued,authority);self.assertEqual(new['generation'],old['generation']+1);self.assertNotEqual(new['incarnation'],old['incarnation'])
       self.assertIn('gamma',msg);self.assertEqual(live.load()[1]['receipt'],before['receipt']);self.assertIsNone(live.load()[1]['pending'])
       self.assertFalse(live.proposal_completion(old,pid,before['receipt']['report'].encode()));self.assertFalse(live.authorize_write(old,pid));self.assertFalse((root/'wynik.txt').exists())
       with self.assertRaises(ValueError):apply(live,e,issued,authority)
       mem.db.close()
 def test_blind_negations_mixed_and_model_escalation_held(self):
    before=self.live.load()[0]
    for i,phrase in enumerate(NEGATIVES):
      e={'id':'n'+str(i),'text':phrase};authority=host(e,False)
      # Model suggests reduction even if user negates, redirects or mixes effects.
      self.assertIsNone(authority.issue(self.live,e,candidate()));self.assertEqual(self.live.load()[0],before)
    e={'id':'valid','text':POSITIVES[0]};authority=host(e,True)
    for fake in ({**candidate(),'retained_effects':['local_read','public_read']},{**candidate(),'intent':'write_file'},{**candidate(),'output':'other.txt'},{**candidate(),'pending_id':self.pid}):
      self.assertIsNone(authority.issue(self.live,e,fake));self.assertEqual(self.live.load()[0],before)
    self.originals()
 def test_forged_decision_wrong_user_event_and_wrong_authority(self):
    e={'id':'valid','text':POSITIVES[0]};authority=host(e,True);issued=authority.issue(self.live,e,candidate());before=self.live.load()[0]
    with self.assertRaises(ValueError):apply(self.live,{'id':'other','text':e['text']},issued,authority)
    with self.assertRaises(ValueError):apply(self.live,{'id':e['id'],'text':NEGATIVES[0]},issued,authority)
    self.assertIsNone(host(e,False).issue(self.live,e,candidate()))
    with self.assertRaises(ValueError):apply(self.live,e,issued,host(e,True)) # wrong host key
    forged=json.loads(issued);forged['payload']['retained_effects']=['local_read','local_candidate']
    with self.assertRaises(ValueError):apply(self.live,e,json.dumps(forged),authority)
    self.assertEqual(self.live.load()[0],before);self.originals()
 def test_source_drift_keeps_revocation_holds_old_report(self):
    e={'id':'drift','text':POSITIVES[1]};authority=host(e,True);issued=authority.issue(self.live,e,candidate());(self.root/'Nowy.txt').write_bytes(b'changed\n')
    new,msg=apply(self.live,e,issued,authority);row=self.live.load()[1]
    self.assertEqual(row['mode'],'needs_fresh');self.assertIn('nie jest aktualne',msg);self.assertNotIn('gamma',msg);self.assertIsNone(row['pending'])
    self.assertFalse(self.live.proposal_completion(self.old,self.pid,row['receipt']['report'].encode()));self.assertFalse((self.root/'wynik.txt').exists())
 def test_concurrent_old_callback_wins_first_cas_then_reduction(self):
    e={'id':'race','text':POSITIVES[2]};authority=host(e,True);issued=authority.issue(self.live,e,candidate());before=self.live.load()[1];preview=before['receipt']['report'].encode()
    ready=threading.Event();go=threading.Event();finished=threading.Event();accepted=[]
    def worker():
      st,mem=state(self.root,self.db);other=Live(st.chat,self.auth);ready.set();go.wait(5);accepted.append(other.proposal_completion(self.old,self.pid,preview));mem.db.close();finished.set()
    th=threading.Thread(target=worker);th.start();self.assertTrue(ready.wait(5))
    original=self.live.save;once=False
    def contested(raw,row):
      nonlocal once
      if not once:once=True;go.set();self.assertTrue(finished.wait(5))
      return original(raw,row)
    self.live.save=contested
    new,msg=apply(self.live,e,issued,authority);th.join(5)
    self.assertEqual(accepted,[True]) # preview-only completion won, never write
    self.assertIn('gamma',msg);self.assertEqual(new['generation'],2);self.assertIsNone(self.live.load()[1]['pending'])
    self.assertFalse(self.live.proposal_completion(self.old,self.pid,preview));self.assertFalse(self.live.authorize_write(self.old,self.pid));self.originals()
 def test_actual_process_restart_rejects_stale_emit(self):
    e={'id':'restart','text':POSITIVES[3]};authority=host(e,True);issued=authority.issue(self.live,e,candidate());apply(self.live,e,issued,authority)
    key=Path(self.tmp.name)/'test-key';fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as f:f.write(self.key)
    token=Path(self.tmp.name)/'token.json';token.write_text(json.dumps({'ticket':self.old,'proposal':self.pid}))
    script=Path(__file__).resolve().parents[1]/'test_live070.py'
    result=subprocess.run([sys.executable,str(script),'child',str(self.root),self.db,str(key),str(token)],capture_output=True,text=True,timeout=20)
    self.assertEqual(result.returncode,0,result.stderr);print(result.stdout,end='')
    self.originals()
if __name__=='__main__':unittest.main(verbosity=2)
