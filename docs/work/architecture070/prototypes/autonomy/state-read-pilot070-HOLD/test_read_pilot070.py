import os,tempfile,unittest,json,threading,subprocess
from pathlib import Path
import goal_contract068 as c,goal_acceptance069 as a
from fixtures070 import state,setup,READ,CRIT
from read_pilot070 import ReadPilot,Hold,sha,ACTIVE,bind
class PilotTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.home=Path(self.tmp.name);self.root=self.home/'project';self.root.mkdir();self.orig=setup(self.root);self.key=os.urandom(32);self.db=self.home/'chat.sqlite';self.st,self.mem=state(self.root,self.db);self.p=ReadPilot(self.st,self.key,enabled=True,now=lambda:1000)
 def tearDown(self):
  self.mem.db.close();self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},self.orig);self.tmp.cleanup()
 def spec(self,read=READ,crit=CRIT):
  rows=a.parse(crit);obs=[];rules=[]
  for i,(path,tool,label,op,value,_) in enumerate(rows):
   sid=f'o{i+1}';obs.append({'id':sid,'path':path,'tool':tool,'metric':label});rules.append({'lhs':sid,'relation':op,'rhs':{'literal':list(value)}})
  return {'goal_sha':sha(read+'\n'+crit),'project':self.st.chat.project_key(),'outcome':'compare','observations':obs,'criteria':rules}
 def prepare(self):
  s=self.spec();return self.p.prepare(READ,CRIT,s,list(self.orig),s,explicit_event=True)
 def restart(self,key=None,enabled=True):
  self.mem.db.close();self.st,self.mem=state(self.root,self.db);self.p=ReadPilot(self.st,self.key if key is None else key,enabled=enabled,now=lambda:1000)
 def test_01_actual(self):
  old=len(self.st.chat.history());x=self.prepare();self.assertFalse(x['source_read']);self.assertEqual(len(self.st.chat.history()),old+1)
  self.assertRaises(Hold,self.p.select,x['token'])
  events=[];r=self.p.select(x['token'],explicit_selection=True,progress=events.append)
  self.assertEqual(r['status'],'verified');self.assertEqual(r['verified_count'],6);self.assertIs(r['criterion_met'],False);self.assertIn('Warunki: 2 spełnionych, 1 niespełnionych.',r['answer']);self.assertEqual(len(events),12)
  self.assertEqual(self.st.chat.last_anchor()['receipt_sha'],r['receipt_sha'])
  v=self.p.verified_receipt(explicit_event=True);self.assertEqual(v['receipt_sha'],r['receipt_sha']);self.assertEqual(len(v['result']['steps']),6)
  self.assertRaises(Hold,self.p.select,x['token'],explicit_selection=True)
  n=len(self.st.chat.history());self.restart();rr=self.p.resume(explicit_resume=True);self.assertEqual(rr['receipt_sha'],r['receipt_sha']);self.assertEqual(len(self.st.chat.history()),n)
 def test_02_cancel_restart(self):
  x=self.prepare();events=[]
  def progress(e):
   events.append(e)
   if e['id']=='s2' and e['event']=='verified':
    worker=threading.Thread(target=self.p.cancel);worker.start();worker.join()
  r=self.p.select(x['token'],explicit_selection=True,progress=progress);self.assertEqual(r['status'],'paused');self.assertEqual(r['verified_count'],2);self.assertEqual(self.st.chat.history()[-1]['role'],'user')
  self.restart();self.assertEqual(self.p.status(explicit_event=True)['verified_count'],2)
  e=[];r=self.p.resume(explicit_resume=True,progress=e.append);self.assertEqual(r['status'],'verified');self.assertFalse(any(x['id'] in ('s1','s2') for x in e));self.assertEqual(r['verified_count'],6)
 def test_03_stale_new_turn(self):
  x=self.prepare()
  def progress(e):
   if e['id']=='s1' and e['event']=='verified':self.st.action('chat_clear',{})
  self.assertRaises(Hold,self.p.select,x['token'],explicit_selection=True,progress=progress)
  self.assertEqual(self.st.chat.history(),[]);self.restart();self.assertRaises(Hold,self.p.resume,explicit_resume=True)
 def test_04_featureoff_wrongkey_tamper(self):
  x=self.prepare();self.p.select(x['token'],explicit_selection=True,cancelled=lambda:True)
  self.restart(os.urandom(32));self.assertRaises(ValueError,self.p.status,explicit_event=True)
  self.restart();raw=self.p.store().load();env=json.loads(raw);env['payload']['turn']+=1
  self.assertTrue(self.p.store().cas(raw,c.canonical(env)));self.assertRaises(ValueError,self.p.resume,explicit_resume=True)
  self.restart(enabled=False);self.assertRaises(Hold,self.p.resume,explicit_resume=True)
  self.assertEqual(self.st.action('chat_clear',{}),{'cleared':True});self.restart();self.assertRaises(Hold,self.p.resume,explicit_resume=True)
 def test_05_unapproved_and_scope(self):
  s=self.spec();bad=c.copy(s) if hasattr(c,'copy') else json.loads(c.canonical(s));bad['criteria'][0]['rhs']={}
  self.assertRaises(Hold,self.p.prepare,READ,CRIT,bad,list(self.orig),bad,explicit_event=True)
  self.assertRaises(Hold,self.p.prepare,READ,CRIT,s,list(self.orig),bad,explicit_event=True)
  self.assertRaises(Hold,self.p.prepare,READ,CRIT,s,['Mono.wav','Logo.png'],s,explicit_event=True)
  self.assertEqual(self.st.chat.history(),[])
  x=self.prepare();self.restart();self.assertRaises(Hold,self.p.select,x['token'],explicit_selection=True)
 def test_06_fresh_ordinary_new_turn(self):
  x=self.prepare();self.p.select(x['token'],explicit_selection=True,cancelled=lambda:True)
  result=self.st.action('chat_send',{'text':'co potrafisz?'})
  self.assertIn('answer',result);self.assertEqual(self.p.status(explicit_event=True)['status'],'inactive');self.assertRaises(Hold,self.p.resume,explicit_resume=True)
 def test_07_partial_failure(self):
  self.orig['Mono.wav']=b'invalid';(self.root/'Mono.wav').write_bytes(b'invalid')
  x=self.prepare();r=self.p.select(x['token'],explicit_selection=True)
  self.assertEqual(r['status'],'inconclusive');self.assertIsNone(r['criterion_met']);self.assertEqual(r['verified_count'],4);self.assertIn('Nie potwierdziłem wszystkich',r['answer']);self.assertRaises(Hold,self.p.verified_receipt,explicit_event=True)
 def test_08_actual_process_exit(self):
  # Separate OS process obtains key only via a private synthetic pipe.
  self.mem.db.close()
  code=r'''from pathlib import Path
import sys,os,goal_acceptance069 as a
from fixtures070 import state,READ,CRIT
from read_pilot070 import ReadPilot,sha
st,mem=state(Path(sys.argv[1]),Path(sys.argv[2]));key=sys.stdin.buffer.read(32)
p=ReadPilot(st,key,enabled=True,now=lambda:1000)
obs=[];rules=[]
for i,(path,tool,label,op,value,_) in enumerate(a.parse(CRIT)):
 sid=f'o{i+1}';obs.append({'id':sid,'path':path,'tool':tool,'metric':label});rules.append({'lhs':sid,'relation':op,'rhs':{'literal':list(value)}})
spec={'goal_sha':sha(READ+'\n'+CRIT),'project':st.chat.project_key(),'outcome':'compare','observations':obs,'criteria':rules}
x=p.prepare(READ,CRIT,spec,['Mono.wav','Logo.png','Tabela.csv'],spec,explicit_event=True)
def stop(e):
 if e['id']=='s3' and e['event']=='started':os._exit(73)
p.select(x['token'],explicit_selection=True,progress=stop)
'''
  proc=subprocess.run([os.environ.get('PYTHON','python'),'-c',code,str(self.root),str(self.db)],input=self.key,capture_output=True,timeout=30)
  self.st,self.mem=state(self.root,self.db);self.p=ReadPilot(self.st,self.key,enabled=True,now=lambda:1000)
  self.assertEqual(proc.returncode,73,proc.stderr.decode())
  self.assertEqual(self.p.status(explicit_event=True)['verified_count'],2)
  events=[];r=self.p.resume(explicit_resume=True,progress=events.append);self.assertEqual(r['status'],'verified');self.assertEqual(events[0]['id'],'s3');self.assertEqual(events[0]['attempt'],2);self.assertFalse(any(x['id'] in ('s1','s2') for x in events))
 def test_09_receipt_presentation_tamper(self):
  x=self.prepare();r=self.p.select(x['token'],explicit_selection=True)
  with self.st.chat.db:self.st.chat.db.execute("UPDATE chat_messages SET content='bogus' WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertRaises(Hold,self.p.verified_receipt,explicit_event=True);self.assertRaises(Hold,self.p.resume,explicit_resume=True)
 def test_10_unseen_actual_goal(self):
  self.orig={'Glos.wav':self.orig['Mono.wav'],'Dane.csv':self.orig['Tabela.csv'],'Miniatura.png':self.orig['Logo.png']}
  for p in self.root.iterdir():p.unlink()
  for name,raw in self.orig.items():(self.root/name).write_bytes(raw)
  for read,crit,selected in (
   ('Podaj liczbę kanałów Glos.wav i liczbę kolumn Dane.csv.','Czy te wyniki spełniają warunki: Glos.wav ma dokładnie 1 kanał i Dane.csv ma dokładnie 2 kolumny?', ['Glos.wav','Dane.csv']),
   ('Ile rekordów jest w Dane.csv, a jaki wymiar ma Miniatura.png?','Porównaj zapisane wyniki z wymaganiami: Dane.csv ma dokładnie 2 rekordy i Miniatura.png ma co najmniej 300 x 200.', ['Dane.csv','Miniatura.png'])):
   spec=self.spec(read,crit);x=self.p.prepare(read,crit,spec,selected,spec,explicit_event=True);r=self.p.select(x['token'],explicit_selection=True)
   self.assertEqual(r['status'],'verified');self.assertEqual(r['verified_count'],4);self.assertIs(r['criterion_met'],True)
   self.assertEqual(self.st.chat.db.execute("SELECT COUNT(*) FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'").fetchone()[0],1)
if __name__=='__main__':unittest.main(verbosity=2)
