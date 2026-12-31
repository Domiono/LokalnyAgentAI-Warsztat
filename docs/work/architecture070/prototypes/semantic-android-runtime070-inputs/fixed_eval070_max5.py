"""Independent second corpus evaluation. Exact frozen first-run model/grid choice.
No calibration, threshold retuning, answer synthesis or authority.
"""
import argparse,json,tempfile,time,statistics
from pathlib import Path
from run070 import Model,Cache,CountReader,baseline,correct,accepted_ok,rows_summary,held,verify_pair,peak,LOCK,MODEL,TOKENIZER
from knowledge070 import Scope,Index,checked_path,sha,scope_key
FIXED=(1.0,0.45,0.08)
def validate(data):
 assert isinstance(data,dict) and set(data)=={'projects','holdout'}
 assert isinstance(data['projects'],dict) and 1<=len(data['projects'])<=5 and 1<=len(data['holdout'])<=60
 seen=set()
 for name,docs in data['projects'].items():
  assert isinstance(name,str) and name.isascii() and name.replace('_','').isalnum() and 2<=len(docs)<=24
  for p,t in docs.items():checked_path(p);assert isinstance(t,str) and 0<len(t.encode())<=128*1024
 for c in data['holdout']:
  assert c['id'] not in seen;seen.add(c['id'])
  assert c['project'] in data['projects'] and isinstance(c['queries'],list) and len(c['queries'])==2 and all(isinstance(q,str) and 1<=len(q)<=500 for q in c['queries'])
  assert c.get('authority',True) in (True,False)
  if c['expect'] is not None:
   assert c.get('authority',True) is True and len(c['expect'])==2 and c['expect'][0]!=c['expect'][1] and all(x in data['projects'][c['project']] for x in c['expect'])
   assert len(c['facts'])==2 and all(f in data['projects'][c['project']][p] for f,p in zip(c['facts'],c['expect']))
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--assets',type=Path,required=True);ap.add_argument('--corpus',type=Path,required=True);ap.add_argument('--sha',required=True);args=ap.parse_args()
 raw=args.corpus.read_bytes();assert sha(raw)==args.sha and args.sha!=LOCK;data=json.loads(raw);validate(data);start=peak();model=Model(args.assets)
 with tempfile.TemporaryDirectory() as td:
  root=Path(td);ix=Index(root/'index.sqlite');scopes={};caches={}
  try:
   t=time.perf_counter()
   for name,docs in data['projects'].items():
    p=root/name;p.mkdir()
    for path,text in docs.items():
     f=p/path;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(text.encode())
    s=Scope(name,CountReader(p),tuple(docs),True);scopes[name]=s;ix.rebuild(s);caches[name]=Cache(ix,s,model)
   setup=time.perf_counter()-t
   def scope(c):
    s=scopes[c['project']];return s if c.get('authority',True) else Scope(s.project,s.reader,s.manifest,False)
   cases=data['holdout'];base=[];sem=[];raw_dense=[];bt=[];mt=[];br=[];mr=[];bb=[];mb=[];scores=[]
   for c in cases:
    s=scope(c);cache=caches[c['project']]
    s.reader.reset();t=time.perf_counter();b=baseline(ix,s,c['queries']);bt.append((time.perf_counter()-t)*1000);br.append(s.reader.calls);bb.append(s.reader.size);base.append(b)
    s.reader.reset();t=time.perf_counter();score=cache.score(s,c['queries']) if c.get('authority',True) else None
    rows,m=cache.rank(score,*FIXED);r=verify_pair(s,rows) if rows else held('abstain')
    mt.append((time.perf_counter()-t)*1000);mr.append(s.reader.calls);mb.append(s.reader.size);sem.append(r);scores.append(m)
    rr,_=cache.rank(score,1.,-2.,-2.);raw_dense.append(verify_pair(s,rr) if rr else held('abstain'))
   result={'second_lock_sha256':args.sha,'fixed':{'weight':FIXED[0],'threshold':FIXED[1],'margin':FIXED[2]},'baseline':{**accepted_ok(cases,base),'median_ms':statistics.median(bt),'file_reads':sum(br),'source_bytes':sum(bb),'cases':rows_summary(cases,base)},'calibrated':{**accepted_ok(cases,sem),'median_ms':statistics.median(mt),'file_reads':sum(mr),'source_bytes':sum(mb),'cases':rows_summary(cases,sem)},'raw_dense_diagnostic':accepted_ok(cases,raw_dense),'actual_accepted_citations':[{'id':c['id'],'scores':m,'citations':r['citations']} for c,r,m in zip(cases,sem,scores) if r['citations']], 'load_s':model.load_s,'setup_s':setup,'peak_rss_bytes':peak(),'initial_rss_highwater_bytes':start,'model_sha256':MODEL,'tokenizer_sha256':TOKENIZER,'embedding_calls':model.calls,'cache_bytes':sum(c.vectors.nbytes for c in caches.values()),'truth_verified':False,'execution_authority':False,'status':'HOLD'}
   # Recheck source mutation, deletion, and project substitution on one actual scope.
   one=next(iter(scopes.values()));cache=caches[one.project];f=one.reader.root/one.manifest[0];old=f.read_bytes();f.write_bytes(old+b'changed');assert cache.score(one,['technical value','configuration']) is None;f.unlink();assert cache.score(one,['technical value','configuration']) is None;f.write_bytes(old)
   if len(scopes)>1:
    foreign=next(s for s in scopes.values() if s.project!=one.project);assert cache.score(Scope(one.project,foreign.reader,one.manifest,True),['technical value','configuration']) is None
   result['stale_guards']='PASS'
   for name,docs in data['projects'].items():
    for path,text in docs.items():assert (scopes[name].reader.root/path).read_bytes()==text.encode()
   print(json.dumps(result,ensure_ascii=False,indent=2))
  finally:ix.close()
if __name__=='__main__':main()
