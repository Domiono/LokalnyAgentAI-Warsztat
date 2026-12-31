import os,tempfile,threading,subprocess,sys,json,unittest
from pathlib import Path
from auth070 import Auth
from fixtures070 import state
from live_goal070 import Live,DOMAIN
READ='Pokaż różnice tekstowe plików Stary.txt i Nowy.txt'
CORRECT='Jednak nic nie zapisuj, pokaż tylko różnice w rozmowie.'
def setup(root):
    (root/'Stary.txt').write_bytes(b'alpha\nbeta\n');(root/'Nowy.txt').write_bytes(b'alpha\ngamma\n')
def child(root,db,keypath,tokenpath):
    st,mem=state(Path(root),db);live=Live(st.chat,Auth(Path(keypath).read_bytes(),DOMAIN));token=json.loads(Path(tokenpath).read_text());raw,row=live.load()
    assert row['generation']==2 and row['pending'] is None
    assert not live.proposal_completion(token['ticket'],token['proposal'],row['receipt']['report'].encode())
    assert not live.authorize_write(token['ticket'],token['proposal'])
    assert live.load()[0]==raw and not (Path(root)/'wynik.txt').exists()
    mem.db.close();print('PASS stale callback after actual process restart rejected')
class LiveTest(unittest.TestCase):
 def test_pending_supersession_and_late_async_completion_restart(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d)/'project';root.mkdir();setup(root);db=str(Path(d)/'db.sqlite')
      key=Path(d)/'host-test-key';fd=os.open(key,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
      with os.fdopen(fd,'wb') as f:f.write(os.urandom(32))
      st,mem=state(root,db);auth=Auth(key.read_bytes(),DOMAIN);live=Live(st.chat,auth);t,p=live.start(READ,'wynik.txt')
      raw,row=live.load();preview=row['receipt']['report'].encode();self.assertIn('usunięte z A 1; dodane w B 1',row['receipt']['report'])
      # Old worker waits while user issues revision. Separate SQLite connection
      # models asynchronous completion; no source or output write code exists.
      ready=threading.Event();go=threading.Event();done=[]
      def worker():
        worker,wm=state(root,db);other=Live(worker.chat,auth);ready.set();go.wait(5);done.append(other.proposal_completion(t,p,preview));wm.db.close()
      th=threading.Thread(target=worker);th.start();self.assertTrue(ready.wait(5))
      newer,answer=live.supersede(t,CORRECT,'chat_only');self.assertEqual(newer['generation'],2);self.assertIn('Zapis anulowany.',answer);self.assertIn('gamma',answer)
      raw2,current=live.load();self.assertEqual(current['receipt'],row['receipt']);self.assertIsNone(current['pending'])
      go.set();th.join(5);self.assertEqual(done,[False]);self.assertEqual(live.load()[0],raw2);self.assertFalse(live.authorize_write(t,p))
      mem.db.close();token=Path(d)/'token.json';token.write_text(json.dumps({'ticket':t,'proposal':p}))
      proc=subprocess.run([sys.executable,__file__,'child',str(root),db,str(key),str(token)],capture_output=True,text=True,timeout=20);self.assertEqual(proc.returncode,0,proc.stderr);print(proc.stdout,end='')
      self.assertEqual({x.name:x.read_bytes() for x in root.iterdir()},{'Stary.txt':b'alpha\nbeta\n','Nowy.txt':b'alpha\ngamma\n'})
 def test_changed_source_holds_old_diff_and_ready_proposal_revoked(self):
    with tempfile.TemporaryDirectory() as d:
      root=Path(d);setup(root);st,mem=state(root);live=Live(st.chat,Auth(os.urandom(32),DOMAIN));t,p=live.start(READ,'wynik.txt')
      row=live.load()[1];self.assertTrue(live.proposal_completion(t,p,row['receipt']['report'].encode()))
      self.assertFalse(live.authorize_write(t,p));(root/'Nowy.txt').write_bytes(b'changed\n')
      _,answer=live.supersede(t,CORRECT,'chat_only');self.assertIn('nie jest aktualne',answer);self.assertNotIn('gamma',answer);self.assertFalse(live.proposal_completion(t,p,row['receipt']['report'].encode()));self.assertFalse((root/'wynik.txt').exists());mem.db.close()
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='child':child(*sys.argv[2:])
    else:unittest.main(verbosity=2)
