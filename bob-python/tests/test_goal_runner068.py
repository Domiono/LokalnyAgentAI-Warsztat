"""Actual existing local tools and SQLite; restart after real process termination."""
import json,os,subprocess,sys,tempfile,time,unittest
from pathlib import Path
from contextlib import closing
import sqlite3
import goal_contract068 as c,goal_runner068 as r
ROOT=Path(__file__).resolve().parents[1]
CHILD=r'''
import json,os,sys,time
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
import goal_read_runner068 as local,natural_read_plan066 as legacy,goal_runner068 as runner
root=Path(os.environ['QA_ROOT']);mode=sys.argv[1]
state=State(Workspace(root/'project'),Memory(str(root/'memory.sqlite')),PhotoOnlyModel());chat=state.chat
text='Najpierw podsumuj kolumnę Cena w pliku Dane.csv, potem w pliku Drugi.csv, następnie w pliku Trzeci.csv'
try:
 if mode=='crash':
  chat.add('user',text);steps,error=legacy.prepare(legacy.request(text));assert not error
  def progress(i,n):
   with (root/'dispatch.txt').open('a') as f:f.write(str(i)+'\n')
  original=legacy.step_report
  reads=[0]
  def interrupt_after_actual_read(chat,step):
   report=original(chat,step);reads[0]+=1
   if reads[0]==2:os._exit(73)
   return report
  legacy.step_report=interrupt_after_actual_read
  local.run(chat,text,steps,progress=progress)
 elif mode=='resume':
  pair=local.recover(chat);assert pair is not None
  def progress(i,n):
   with (root/'dispatch.txt').open('a') as f:f.write(str(i)+'\n')
  row=local.run(chat,*pair,resume=True,progress=progress);print(json.dumps(row,ensure_ascii=False),flush=True)
 else:raise AssertionError(mode)
finally:state.m.db.close()
'''
class Life(unittest.TestCase):
 def test_actual_process_death_resume_existing_tools_and_db(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);project=root/'project';project.mkdir()
   for name,value in [('Dane.csv',3),('Drugi.csv',5),('Trzeci.csv',7)]: (project/name).write_text('Nazwa,Cena\na,'+str(value)+'\n')
   env={**os.environ,'HOME':td,'USERPROFILE':td,'QA_ROOT':td}
   first=subprocess.run([sys.executable,'-c',CHILD,'crash'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=20)
   self.assertEqual(first.returncode,73,first.stderr)
   with closing(sqlite3.connect(root/'memory.sqlite')) as db:
    checkpoint=json.loads(db.execute('SELECT value FROM chat_options WHERE name=?',(r.KEY,)).fetchone()[0]);self.assertEqual(checkpoint['phase'],'running');self.assertEqual(checkpoint['next'],1);self.assertEqual(checkpoint['inflight'],'s2')
   (project/'Dane.csv').write_text('Nazwa,Cena\na,999\n')
   second=subprocess.run([sys.executable,'-c',CHILD,'resume'],cwd=ROOT,env=env,capture_output=True,text=True,timeout=20)
   self.assertEqual(second.returncode,0,second.stderr);final=json.loads(second.stdout.strip());self.assertEqual(final['phase'],'done');self.assertEqual(final['next'],3)
   self.assertIn('Suma: 3',final['reports'][0]['result']['message']);self.assertIn('Suma: 5',final['reports'][1]['result']['message']);self.assertIn('Suma: 7',final['reports'][2]['result']['message'])
   self.assertEqual((root/'dispatch.txt').read_text().splitlines(),['1','2','2','3']);self.assertIn('999',(project/'Dane.csv').read_text())
   print('Actual process killed with in-flight step2; original verified step1 retained; explicit resume retries only read step2 then3')
 def test_cancel_budget_unverified_and_identity_hold(self):
  class Store:
   raw=None
   def load(self):return self.raw
   def save(self,x):self.raw=x
   def clear(self):self.raw=None
  p=c.build('a'*64,'b'*64,[{'id':f's{i}','tool':'read','effect':'local_read','args':{}} for i in range(3)])
  def call(store,adapter,**kw):return r.run(p,store,adapter,lambda s,v:v['evidence'].get('observed')==s['id'],validate_plan=c.valid_plan,validate_result=c.valid_result,**kw)
  observed=[]
  def adapter(step):observed.append(step['id']);return c.step_result(step,'verified',{'observed':step['id']},'Actual bounded output')
  store=Store();a=call(store,adapter,cancelled=lambda:len(observed)==1);self.assertEqual(a['phase'],'paused');self.assertEqual(a['next'],1)
  b=call(store,adapter,resume=True);self.assertEqual(b['phase'],'done');self.assertEqual(observed,['s0','s1','s2'])
  store=Store();zero=call(store,adapter,seconds=.1,clock=iter([0,.2]).__next__);self.assertEqual(zero['reason'],'budget');self.assertEqual(zero['next'],0)
  bad=call(store,lambda step:c.step_result(step,'verified',{'observed':'unproven'},'claim'),resume=True);self.assertEqual(bad['phase'],'blocked');self.assertEqual(bad['next'],0)
  with self.assertRaises(ValueError):r.run(c.build('c'*64,'b'*64,p['steps']),store,adapter,lambda s,x:True,validate_plan=c.valid_plan,validate_result=c.valid_result,resume=True)
  with self.assertRaises(ValueError):r.run(c.build('a'*64,'b'*64,[{'id':'x','tool':'write','effect':'local_candidate','args':{}}]),Store(),adapter,lambda s,x:True,validate_plan=c.valid_plan,validate_result=c.valid_result)
  self.assertEqual(len(observed),3)
 def test_checkpoint_commit_failure_prevents_tool_and_corruption_holds(self):
  class Store:
   raw=None;count=0
   def load(self):return self.raw
   def save(self,x):
    self.count+=1
    if self.count==3:raise IOError('durable storage failure')
    self.raw=x
  p=c.build('a'*64,'b'*64,[{'id':'s1','tool':'read','effect':'local_read','args':{}}])
  store=Store()
  with self.assertRaises(IOError):r.run(p,store,lambda s:self.fail('dispatch without durable record'),lambda s,x:True,validate_plan=c.valid_plan,validate_result=c.valid_result)
  self.assertEqual(json.loads(store.raw)['phase'],'ready')
  store.count=0;store.raw=store.raw.replace('ready','done')
  with self.assertRaises(ValueError):r.run(p,store,lambda s:self.fail('malformed state dispatch'),lambda s,x:True,validate_plan=c.valid_plan,validate_result=c.valid_result,resume=True)
 def test_measured_sqlite_checkpoint_overhead(self):
  class Store:
   def __init__(self,db):self.db=db
   def load(self):
    row=self.db.execute('select value from cp').fetchone();return None if row is None else row[0]
   def save(self,raw):
    with self.db:self.db.execute('delete from cp');self.db.execute('insert into cp values (?)',(raw,))
  p=c.build('a'*64,'b'*64,[{'id':f's{i}','tool':'read','effect':'local_read','args':{}} for i in range(6)])
  with tempfile.TemporaryDirectory() as d,closing(sqlite3.connect(Path(d)/'state.sqlite')) as db:
   db.execute('create table cp(value text)');store=Store(db);times=[]
   for _ in range(20):
    t=time.perf_counter();row=r.run(p,store,lambda s:c.step_result(s,'verified',{'observed':s['id']},'synthetic checked read'),lambda s,v:v['evidence']['observed']==s['id'],validate_plan=c.valid_plan,validate_result=c.valid_result);times.append(time.perf_counter()-t);self.assertEqual(row['next'],6)
   print(f'20 six-step synthetic runs, actual durable SQLite checkpoint time median {sorted(times)[10]*1000:.2f}ms; checkpoint {len(store.load().encode())} bytes; no model')
if __name__=='__main__':unittest.main()
