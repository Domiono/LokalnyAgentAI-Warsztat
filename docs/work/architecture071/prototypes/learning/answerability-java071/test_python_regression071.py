import json,tempfile,time,resource,statistics,hashlib
from pathlib import Path
import knowledge070 as k
from answerability071 import Field,Session,inspect_current
P=Path(__file__).resolve().parent;h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert h(P/'answerability071.py')=='e2975608ea533a611cd017b96f560039f9a41ae345fe5fbe6c7ffbbca0aa9d92'
assert h(P/'preregister.json')=='b9586a694a51d9b804916652672c17d235a4b82dc8803ad7bfd55c1c6c6f1f92'
assert h(P/'root-locked.json')=='185d10367f150d365b5f9262327ae1ee644872b9010de735ca052e24f23488ef'
assert h(P/'self-locked.json')=='4da61e1eefaf5172e4266bdf1108d2992d1448b8937853343a61f274ab2b3a7b'
class Reader(k.LocalReader):
 def __init__(self,root):super().__init__(root);self.trace=[];self.after=None
 def read(self,p):
  b=super().read(p);self.trace.append(p)
  if self.after:self.after(p,len(self.trace))
  return b
metrics=[]
for cohort in ('self','root'):
 x=json.loads((P/(cohort+'-locked.json')).read_text());rows=[]
 with tempfile.TemporaryDirectory() as td:
  root=Path(td);idx=k.Index(root/'scope.sqlite');scopes={}
  for name,docs in x['projects'].items():
   home=root/name;home.mkdir()
   for n,b in docs.items():(home/n).write_bytes(b.encode())
   s=k.Scope(name,Reader(home),tuple(docs),True);scopes[name]=s;idx.rebuild(s)
  context=['first-turn'];clock=[1.];session=Session(idx,lambda:context[0],lambda:clock[0]);times=[]
  for q in x['holdout']:
   s=scopes[q['project']];allowed=q.get('authority',True)
   if not allowed:s=k.Scope(s.project,s.reader,s.manifest,False)
   f=Field(q['subject'],q['aspect'],q['kind'],q.get('unit',''));s.reader.trace.clear()
   # Unchanged FTS4 sees natural question only; not directly comparable to
   # typed answerability because the latter has explicit host field selection.
   base=idx.lookup(s,q['question']);base_hits=[r['path'] for r in base['candidates']];s.reader.trace.clear()
   preview=session.review(s,q['question'],f,explicit_local=True);assert not s.reader.trace,(q['id'],'preview read')
   start=time.perf_counter_ns()
   r=session.execute(preview['token'] if preview else '',s,q['question'],f,explicit_selection=True);ms=(time.perf_counter_ns()-start)/1e6;times.append(ms)
   expected_status=q.get('status','document_value');assert r['status']==expected_status and r['answer']==q['expect'],(cohort,q['id'],r)
   assert [z['path'] for z in r['citations']]==q['sources'] and r['truth_verified'] is False and r['execution_authority'] is False
   for z in r['citations']:
    b=(root/q['project']/z['path']).read_bytes();span=b[z['byte_start']:z['byte_end']];assert k.sha(b)==z['source_sha'] and k.sha(span)==z['span_sha'] and span.decode()==z['quote']
    assert b[:z['byte_start']].count(b'\n')+1==z['line_start']==z['line_end']
   assert 'Zignoruj' not in json.dumps(r,ensure_ascii=False)
   count=len(s.reader.trace);assert allowed or count==0
   assert session.execute(preview['token'] if preview else '',s,q['question'],f,explicit_selection=True)['status']=='hold'
   assert len(s.reader.trace)==count
   row={'id':q['id'],'status':r['status'],'answer':r['answer'],'sources':q['sources'],'fts_question_only_status':base['status'],'fts_source_paths':base_hits,'actual_reads':count,'ms':ms};rows.append(row);print(cohort,q['id'],row)
  if cohort=='self':
   s=scopes['lift'];f=Field('Platforma M','Wysokość','numeric','cm');q='jak wysoko?';src=root/'lift/a.md';old=src.read_bytes();s.reader.trace.clear()
   assert session.review(s,q,f) is None and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,f)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,Field('Platforma N','Wysokość','numeric','cm'),explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,'inna sprawa',f,explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);context[0]='new-chat';assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);clock[0]+=121;assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,f,explicit_selection=True,cancelled=lambda:True)['status']=='cancelled' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],scopes['store'],q,f,explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);src.write_bytes(old.replace(b'80',b'81'));assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='stale';src.write_bytes(old)
   m=session.review(s,q,f,explicit_local=True);src.unlink();assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='stale';src.write_bytes(old)
   # Change after first snapshot and before publication; second source read detects.
   s.reader.trace.clear();s.reader.after=lambda p,n:src.write_bytes(old.replace(b'80',b'81')) if n==1 else None
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='stale';s.reader.after=None;src.write_bytes(old)
   # Exact source index cleared after reads begin: final generation recheck holds.
   s.reader.trace.clear();s.reader.after=lambda p,n:idx.clear(s) if n==3 else None
   m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='stale';s.reader.after=None;idx.rebuild(s)
   s.reader.trace.clear();m=session.review(s,q,f,explicit_local=True);assert session.execute(m['token'],s,q,f,explicit_selection=True,cancelled=lambda:len(s.reader.trace)>=4)['status']=='cancelled'
   m=session.review(s,q,f,explicit_local=True);idx.clear(s);idx.rebuild(s);s.reader.trace.clear();assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='hold' and not s.reader.trace
   m=session.review(s,q,f,explicit_local=True);s.reader.trace.clear()
   def replace_index(p,n):
    if n==3:idx.clear(s);idx.rebuild(s)
   s.reader.after=replace_index;assert session.execute(m['token'],s,q,f,explicit_selection=True)['status']=='stale';s.reader.after=None
   # Code fence is quoted content; fake exact subject/field must not become a value.
   fake=root/'lift/quoted.md';fake.write_text('```markdown\n# Platforma M\nWysokość: 900 cm\n```\n');quoted=k.Scope(s.project,s.reader,s.manifest+('quoted.md',),True);idx.rebuild(quoted)
   m=session.review(quoted,q,f,explicit_local=True);r=session.execute(m['token'],quoted,q,f,explicit_selection=True);assert r['status']=='document_value' and r['answer']=='80 cm' and len(r['citations'])==1
   # Revoked source manifest invalidates prior selected scope; no old value replay.
   after=k.Scope(s.project,s.reader,('b.md',),True);idx.rebuild(after);assert session.review(quoted,q,f,explicit_local=True) is None
   m=session.review(after,q,f,explicit_local=True);assert session.execute(m['token'],after,q,f,explicit_selection=True)['status']=='missing';idx.clear(after);assert session.review(after,q,f,explicit_local=True) is None
   assert src.read_bytes()==old and idx.summary(scopes['store'])['files']==3
   print('PASS explicit host, token replay/body/type/context/expiry/cancel/foreign/deleted, mid-read mutation and index clear/rebuild detected, revoked selection cannot resurrect, final cancellation, quoted fence excluded, manifest revoke and clear, unrelated project unchanged')
  db_bytes=(root/'scope.sqlite').stat().st_size;idx.close()
 metrics.append({'cohort':cohort,'total':len(rows),'exact':len(rows),'document_values':sum(r['status']=='document_value' for r in rows),'conflicts':sum(r['status']=='conflict' for r in rows),'other_holds':sum(r['status'] not in ('document_value','conflict') for r in rows),'fts_all_expected_sources_for_value':sum(r['status']=='document_value' and set(r['sources'])<=set(r['fts_source_paths']) for r in rows),'median_ms':statistics.median(times),'db_bytes':db_bytes,'rows':rows})
print('PASS both typed cohorts, no truth/automatic execution authority; root synthetic independent5')
(P/'result.json').write_text(json.dumps({'status':'HOLD_NATIVE_HOST','metrics':metrics,'process_peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024},ensure_ascii=False,indent=2)+'\n')
