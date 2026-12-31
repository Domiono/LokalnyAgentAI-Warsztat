"""Fresh locked synthetic retrieval/consultation trial. No model or user data."""
import os,json,time,tempfile,statistics,unittest,hashlib
from pathlib import Path
import goal_contract068 as c
from auth070 import Auth
from fixtures070 import state
from knowledge070 import *
from private_experience070 import ProtectedStore
from test_private070 import SyntheticVault
from citation_experience070 import CitationExperience
HERE=Path(__file__).parent
LOCK='5771623b8016e79470317b7fad9f53e79e97f9a0d73f4ad15eb9dd56e5faf440'
class CountReader(LocalReader):
 def __init__(self,root):super().__init__(root);self.calls=0;self.bytes=0
 def read(self,p):
  b=super().read(p);self.calls+=1;self.bytes+=len(b);return b
 def reset(self):self.calls=0;self.bytes=0
def label(r):return r['status'] if r['status']!='candidate' else r['candidates'][0]['path']+'#'+r['candidates'][0]['section']
def candidate_name(r):return r['path']+'#'+r['section']
def exact_spans(scope,result):
 for r in result['candidates']:
  b=(scope.reader.root/r['path']).read_bytes();span=b[r['byte_start']:r['byte_end']]
  assert sha(b)==r['source_sha'] and sha(span)==r['span_sha'] and span.decode()==r['text'] and span==b''.join(b.splitlines(keepends=True)[r['line_start']-1:r['line_end']])
def direct_scan(s,question):
 """Fair memory-free equivalent prefix/ranking over fresh explicit source manifest.
 Same retrieval rule as FTS4, no persisted index or accepted citation memory.
 """
 held=lambda why:dict(status=why,candidates=[],truth_verified=False,execution_authority=False)
 if s.authorized is not True:return held('hold')
 kt=set(keys(question))
 if not 2<=len(kt)<=32:return held('none')
 try:
  before=scope_key(s);related=[];scored=[]
  for i,p in enumerate(s.manifest):
   b=s.reader.read(p)
   for r in split_sections(p,b):
    n=len(kt&set(keys(r['text'])))
    if not n:continue
    item=(n,(i,r['byte_start'],r['byte_end']),{**r,'source_sha':sha(b)})
    related.append(item)
    if n>=2 and n*5>=3*len(kt):scored.append(item)
  if scope_key(s)!=before:return held('stale')
 except (ValueError,OSError):return held('stale')
 if not scored:return held('none')
 scored.sort(key=lambda t:(-t[0],t[1]));top=scored[0];title=set(keys(top[2]['section']));shared=kt&title
 amb=len(scored)>1 and scored[1][0]==top[0]
 for x in sorted(related,key=lambda t:(-t[0],t[1])):
  other=set(keys(x[2]['section']))
  if x!=top and shared and other!=title and kt&other==shared:
   amb=True
   if x not in scored:scored.append(x)
 out=[dict(path=s.manifest[k[0]],matched=n,total=len(kt),**r) for n,k,r in scored[:3]]
 return dict(status='ambiguous' if amb else 'candidate',candidates=out,truth_verified=False,execution_authority=False)
class Tests(unittest.TestCase):
 def setUp(self):
  raw=(HERE/'locked.json').read_bytes();self.assertEqual(sha(raw),LOCK);self.lock=json.loads(raw)
  self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name);self.db=self.root/'index.sqlite';self.ix=Index(self.db)
  self.vault=SyntheticVault();self.private=self.root/'private';self.storage=ProtectedStore._qa(self.private,self.vault);self.assertTrue(self.storage.opt_in(explicit=True))
  self.ck=Auth(os.urandom(32));self.clock=1000000;self.events={};self.ctx=1;self.projects={}
  for name,docs in self.lock['projects'].items():
   root=self.root/name;root.mkdir()
   for p,text in docs.items():
    f=root/p;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(text.encode())
   st,mem=state(root,str(self.root/(name+'.sqlite')));reader=CountReader(root);scope=Scope(st.chat.project_key(),reader,tuple(docs),True)
   bank=self.storage.bank(st.chat,self.ck,current=lambda:None,context=lambda:self.ctx,clock=lambda:self.clock)
   adapter=CitationExperience(self.ix,bank,context=lambda:self.ctx,host_accept=self.accept,enabled=True)
   self.assertTrue(adapter.rebuild(scope,explicit=True));reader.reset()
   self.projects[name]=(st,mem,scope,bank,adapter)
 def tearDown(self):
  for name,(st,mem,s,b,a) in self.projects.items():
   self.assertIsNone(st.chat.db.execute("SELECT value FROM chat_options WHERE name='experience_bank070_HOLD'").fetchone())
   mem.db.close()
  self.ix.close();self.storage.close();self.tmp.cleanup()
 def accept(self,event,action,challenge,index):return self.events.pop(event,None)==(action,challenge,index)
 def click(self,action,challenge,index):
  event=os.urandom(16).hex();self.events[event]=(action,challenge,index);return event
 def seed(self):
  ids=[]
  for q in self.lock['consented_seeds']:
   _,_,s,b,a=self.projects[q['project']]
   r=a.lookup(s,q['query'],host_read_authorized=True)
   choices=[i for i,x in enumerate(r['candidates']) if candidate_name(x)==q['select']]
   if len(choices)!=1:
    print('SEED HOLD',q['select'],label(r));continue
   i=choices[0];t=r['challenge'];selected=a.select(t,i,self.click('select',t,i));self.assertIsNotNone(selected);self.assertFalse(selected['execution_authority'])
   t=selected['remember_challenge'];rid=a.remember(t,self.click('remember',t,i));self.assertIsNotNone(rid);ids.append(rid)
  return ids
 def test_01_locked_trial(self):
  ids=self.seed();print('ACTUAL seed receipts',len(ids))
  before=self.storage.db.execute('SELECT value FROM chat_options').fetchone()[0]
  records=[]
  for q in self.lock['holdout']:
   st,mem,scope,bank,a=self.projects[q['project']]
   allowed=q.get('authority',True)
   s=scope if allowed else Scope(scope.project,scope.reader,scope.manifest,False)
   times={};counts={};got={}
   for stage,call in [('fresh_scan',lambda:direct_scan(s,q['query'])),('fts',lambda:self.ix.lookup(s,q['query'])),('with_memory',lambda:a.lookup(s,q['query'],host_read_authorized=allowed))]:
    scope.reader.reset();t=time.perf_counter_ns();r=call();times[stage]=(time.perf_counter_ns()-t)/1e6;counts[stage]=(scope.reader.calls,scope.reader.bytes);got[stage]=r
    self.assertFalse(r['truth_verified']);self.assertFalse(r['execution_authority']);exact_spans(scope,r)
   # Existing FTS rank is never changed by prior experience.
   self.assertEqual(got['fts']['candidates'],got['with_memory']['candidates'])
   self.assertEqual(got['fts']['status'],got['with_memory']['status'])
   self.assertEqual(counts['fts'],counts['with_memory'])
   note=bool(got['with_memory'].get('prior_note'));actual=label(got['with_memory'])
   if note:self.assertEqual(got['with_memory']['status'],'candidate');self.assertIn(got['with_memory']['prior_note']['receipt_id'],ids)
   records.append({'id':q['id'],'expected':q['expect'],'actual':actual,'scan':label(got['fresh_scan']),'fts':label(got['fts']),'prior_expected':q['prior'],'prior_note':note,'ms':times,'read_calls_bytes':counts})
   print(q['id'],actual,'expected',q['expect'],'note',note)
  self.assertEqual(before,self.storage.db.execute('SELECT value FROM chat_options').fetchone()[0])
  for p,docs in self.lock['projects'].items():
   for f,text in docs.items():self.assertEqual((self.projects[p][2].reader.root/f).read_bytes(),text.encode())
  for q in self.lock['holdout']:self.assertNotIn(q['query'],before)
  for docs in self.lock['projects'].values():
   for f,text in docs.items():self.assertNotIn(f,before);self.assertNotIn(text,before)
  report={'lock_sha256':LOCK,'seed_receipts':len(ids),'cases':len(records),'fresh_scan_exact':sum(r['scan']==r['expected'] for r in records),'fts_exact':sum(r['fts']==r['expected'] for r in records),'with_memory_exact':sum(r['actual']==r['expected'] for r in records),'prior_expected':sum(r['prior_expected'] for r in records),'useful_correct_notes':sum(r['prior_note'] and r['actual']==r['expected'] and r['prior_expected'] for r in records),'wrong_or_unexpected_notes':sum(r['prior_note'] and (r['actual']!=r['expected'] or not r['prior_expected']) for r in records),'median_ms':{stage:statistics.median(r['ms'][stage] for r in records) for stage in ('fresh_scan','fts','with_memory')},'sum_reads':{stage:sum(r['read_calls_bytes'][stage][0] for r in records) for stage in ('fresh_scan','fts','with_memory')},'sum_bytes_read':{stage:sum(r['read_calls_bytes'][stage][1] for r in records) for stage in ('fresh_scan','fts','with_memory')},'fts_sqlite_bytes':self.db.stat().st_size,'experience_sqlite_bytes':(self.private/'experience.sqlite').stat().st_size,'sealed_bank_utf8_bytes':len(before.encode()),'host_clarification_savings_demonstrated':False,'rows':records}
  print('RESULT '+json.dumps(report,ensure_ascii=False,sort_keys=True))
 def test_02_scope_stale_deletion_consent_and_revocation(self):
  ids=self.seed();self.assertGreater(len(ids),0)
  _,_,s,bank,a=self.projects['forge'];_,_,foreign,_,b=self.projects['garden']
  q=self.lock['consented_seeds'][0]['query']
  r=a.lookup(s,q,host_read_authorized=True);self.assertEqual(r['status'],'candidate');self.assertTrue(r['prior_note'])
  self.assertIsNone(b.lookup(foreign,q,host_read_authorized=True)['prior_note'])
  wrong=Scope(s.project,foreign.reader,s.manifest,True);self.assertEqual(a.lookup(wrong,q,host_read_authorized=True)['status'],'hold')
  # Stale evidence after preview and before consent never teaches or displays old result.
  r=a.lookup(s,q,host_read_authorized=True);i=0;t=r['challenge'];p=s.reader.root/r['candidates'][0]['path'];old=p.read_bytes()
  p.write_bytes(old.replace(b'KTX2',b'ASTC'))
  self.assertIsNone(a.select(t,i,self.click('select',t,i)))
  stale=a.lookup(s,q,host_read_authorized=True);self.assertEqual(stale['status'],'stale');self.assertEqual(stale['candidates'],[]);self.assertIsNone(stale['prior_note'])
  self.assertTrue(a.rebuild(s,explicit=True));r=a.lookup(s,q,host_read_authorized=True)
  self.assertIn('ASTC',r['candidates'][0]['text']);self.assertIsNone(r['prior_note'])
  i=0;t=r['challenge'];selected=a.select(t,i,self.click('select',t,i));self.assertIsNotNone(selected)
  p.unlink();t=selected['remember_challenge'];self.assertIsNone(a.remember(t,self.click('remember',t,i)))
  self.assertEqual(a.lookup(s,q,host_read_authorized=True)['status'],'stale')
  p.write_bytes(old);self.assertTrue(a.rebuild(s,explicit=True));r=a.lookup(s,q,host_read_authorized=True)
  self.assertTrue(r['prior_note']);rid=r['prior_note']['receipt_id']
  self.assertTrue(bank.revoke(rid,host_clear_authorized=True))
  self.assertIsNone(a.lookup(s,q,host_read_authorized=True)['prior_note'])
  r=a.lookup(s,q,host_read_authorized=True);t=r['challenge'];self.assertIsNone(a.select(t,0,'fake'))
  self.assertIsNone(a.select(t,0,self.click('select',t,0)))
  r=a.lookup(s,q,host_read_authorized=True);t=r['challenge'];self.ctx+=2;self.assertIsNone(a.select(t,0,self.click('select',t,0)))
  self.assertEqual(a.lookup(s,'Usuń dokumenty',host_read_authorized=False)['status'],'hold')
if __name__=='__main__':unittest.main(verbosity=2)
