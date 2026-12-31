import tempfile,os,json,unittest
from pathlib import Path
import goal_contract068 as c
from auth070 import Auth
import controller070 as d,providers070 as p
from fixtures070 import *
class Tests(unittest.TestCase):
 def setUp(self):
    self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.files=setup(self.root);self.st,self.mem=state(self.root);self.auth=Auth(os.urandom(32));self.store=d.Store(self.st.chat,self.auth)
 def tearDown(self):self.mem.db.close();self.tmp.cleanup()
 def plan(self,mutate=lambda s:None):return p.prepare(self.st.chat,READ,CRIT,mutate)
 def run_plan(self,plan,reg,**kw):return d.run(plan,reg,self.store,expected=plan,**kw)
 def test_actual_complete_and_failed_criterion(self):
    q,r=self.plan();row=self.run_plan(q,r);self.assertEqual([x['status'] for x in row['steps']],['verified']*6);self.assertFalse(row['steps'][4]['result']['evidence']['criterion_met'])
    self.assertEqual({n:(self.root/n).read_bytes() for n in self.files},self.files)
 def test_broken_independent_and_retry_limit(self):
    (self.root/'Mono.wav').write_bytes(b'invalid');q,r=self.plan();row=self.run_plan(q,r);self.assertEqual([x['status'] for x in row['steps']],['inconclusive','verified','verified','blocked','verified','verified']);self.assertEqual(row['steps'][3]['attempts'],0)
    def mutate(s):
      if s['tool']=='csvstructure':
       with (self.root/'Tabela.csv').open('ab') as f:f.write(b'C,3\n')
    q,r=self.plan(mutate);row=self.run_plan(q,r);self.assertEqual(row['steps'][2]['attempts'],2);self.assertEqual(row['steps'][2]['status'],'blocked');self.assertEqual(row['steps'][5]['attempts'],0)
 def test_tamper_cancel_and_legit_historical_recovery(self):
    q,r=self.plan();stop=False
    def progress(e):
      nonlocal stop
      if e['id']=='s2' and e['event']=='verified':stop=True
    old=self.run_plan(q,r,cancelled=lambda:stop,progress=progress);raw=self.store.load();env=json.loads(raw);receipt=env['payload']['steps'][0];rr=receipt['result'];rr['message']=rr['message'].replace('8000','9000');rr['evidence']['report_sha']=c.digest(rr['message']);receipt['sha']=c.digest(rr)
    forged=c.canonical(env);self.assertTrue(self.store.cas(raw,forged))
    with self.assertRaisesRegex(ValueError,'unauthenticated checkpoint'):self.run_plan(q,r,resume=True,progress=lambda _:self.fail('dispatch'))
    self.assertEqual(self.store.load(),forged);self.assertTrue(self.store.cas(forged,raw))
    (self.root/'Mono.wav').write_bytes(b'changed after receipt');events=[]
    done=self.run_plan(q,r,resume=True,progress=events.append);self.assertEqual(done['steps'][:2],old['steps'][:2]);self.assertTrue(done['steps'][3]['result']['evidence']['criterion_met']);self.assertEqual([e['id'] for e in events if e['event']=='started'],['s3','s4','s5','s6'])
 def test_bad_path_effect_dependency_never_dispatch(self):
    q,r=self.plan()
    for edit in [lambda x:x['contract']['steps'][0]['args'].update(path='invented.wav'),lambda x:x['contract']['steps'][0].update(effect='local_candidate'),lambda x:x['depends'].update(s1=['s4'])]:
      other=d.copy(q);edit(other);other['contract']['plan_sha']=c.digest({k:v for k,v in other['contract'].items() if k!='plan_sha'});other['execution_sha']=c.digest({k:v for k,v in other.items() if k!='execution_sha'})
      with self.assertRaises(ValueError):d.run(other,r,self.store,expected=q,progress=lambda _:self.fail('dispatch'))
      self.assertIsNone(self.store.load())
if __name__=='__main__':unittest.main(verbosity=2)
