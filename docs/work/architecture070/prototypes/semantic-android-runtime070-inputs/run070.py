"""Fresh locked two-source evidence retrieval experiment. No authority or answer synthesis.
Baseline-only allowed if cached official local model/runtime unavailable.
"""
import argparse,json,os,tempfile,time,statistics,hashlib
from pathlib import Path
from knowledge070 import *
HERE=Path(__file__).parent
LOCK='6f5882db430cdcae7e96f5e2364a3f9f433f0fdc9b9332671eab8458f52571fa'
MODEL='98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f'
TOKENIZER='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
# Fixed calibration-only grid; not tuned on heldout.
GRID=[(weight,threshold,margin) for weight in (1.0,0.7,0.4) for threshold in (0.25,0.35,0.45,0.55,0.65,0.75) for margin in (0.02,0.05,0.08,0.12)]
def peak():
 return int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines() if x.startswith('VmHWM:')))*1024
def digest_file(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
class CountReader(LocalReader):
 def __init__(self,p):super().__init__(p);self.calls=0;self.size=0
 def read(self,p):
  b=super().read(p);self.calls+=1;self.size+=len(b);return b
 def reset(self):self.calls=0;self.size=0

class Model:
 def __init__(self,assets):
  p=assets/'model_quint8_avx2.onnx';t=assets/'tokenizer.json'
  assert digest_file(p)==MODEL and digest_file(t)==TOKENIZER
  import numpy as np,onnxruntime as ort
  from tokenizers import Tokenizer
  self.np=np;assert ort.__version__=='1.22.1'
  opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
  at=time.perf_counter();self.session=ort.InferenceSession(str(p),sess_options=opts,providers=['CPUExecutionProvider']);self.tok=Tokenizer.from_file(str(t));assert self.session.get_providers()==['CPUExecutionProvider']
  pad=next(x for x in ('[PAD]','<pad>') if self.tok.token_to_id(x) is not None);self.tok.enable_truncation(max_length=128);self.tok.enable_padding(pad_id=self.tok.token_to_id(pad),pad_token=pad)
  self.names={i.name for i in self.session.get_inputs()};assert {'input_ids','attention_mask'}.issubset(self.names) and self.names.issubset({'input_ids','attention_mask','token_type_ids'})
  self.load_s=time.perf_counter()-at;self.calls=0
 def embed(self,text):
  n=self.np;out=[]
  for i in range(0,len(text),4):
   enc=self.tok.encode_batch(text[i:i+4]);length=len(enc[0].ids);self.calls+=1
   inp={'input_ids':n.array([e.ids for e in enc],dtype=n.int64),'attention_mask':n.array([e.attention_mask for e in enc],dtype=n.int64)}
   if 'token_type_ids'in self.names:inp['token_type_ids']=n.array([e.type_ids for e in enc],dtype=n.int64)
   y=[x for x in self.session.run(None,inp) if isinstance(x,n.ndarray) and x.shape==(len(enc),length,384)];assert len(y)==1
   mask=inp['attention_mask'][:,:,None].astype(n.float32);v=(y[0].astype(n.float32)*mask).sum(1)/n.maximum(mask.sum(1),1);norm=n.linalg.norm(v,axis=1,keepdims=True)
   assert n.all(n.isfinite(v)) and n.all(norm>0);out.append(v/norm)
  return n.concatenate(out)
def held(reason):return {'status':reason,'citations':[],'truth_verified':False,'execution_authority':False}
def verify_pair(scope,rows):
 # Independently re-read both selected distinct source spans after ranking.
 try:
  if len(rows)!=2 or rows[0]['path']==rows[1]['path']:return held('ambiguous')
  before=scope_key(scope)
  for r in rows:
   b=scope.reader.read(r['path']);span=b[r['byte_start']:r['byte_end']]
   if sha(b)!=r['source_sha'] or sha(span)!=r['span_sha'] or span.decode()!=r['text'] or span!=b''.join(b.splitlines(keepends=True)[r['line_start']-1:r['line_end']]):return held('stale')
  if scope_key(scope)!=before:return held('stale')
  return {'status':'candidate_pair','citations':rows,'truth_verified':False,'execution_authority':False}
 except (OSError,ValueError,TypeError,KeyError):return held('stale')
def baseline(ix,scope,queries):
 if scope.authorized is not True:return held('hold')
 parts=[ix.lookup(scope,q) for q in queries]
 if any(p['status']!='candidate' or not p['candidates'] for p in parts):
  return held('stale' if any(p['status']=='stale' for p in parts) else 'abstain')
 return verify_pair(scope,[p['candidates'][0] for p in parts])
class Cache:
 def __init__(self,ix,scope,model):
  self.ix=ix;self.scope=scope;self.model=model;self.identity=scope_key(scope)
  self.docs,self.sec=ix.snapshot(scope)
  self.keys=sorted(self.sec)
  self.vectors=model.embed([self.sec[k]['text'] for k in self.keys])
 def current(self,scope):
  if type(scope) is not Scope or scope.authorized is not True:return False
  try:
   if scope_key(scope)!=self.identity:return False
   docs,sec=self.ix.snapshot(scope)
   if scope_key(scope)!=self.identity or docs!=self.docs or sec!=self.sec:return False
   # Compare actual full manifest and section/token persistence, not trust cached vectors.
   if self.ix.db.execute('SELECT manifest_sha FROM scopes WHERE project=?',(scope.project,)).fetchone()!=(self.identity,):return False
   if dict(self.ix.db.execute('SELECT ordinal,digest FROM source WHERE project=?',(scope.project,)))!=docs:return False
   found={}
   for i,l,r,start,end,d,k in self.ix.db.execute('SELECT c.ordinal,c.first_line,c.last_line,c.start_byte,c.end_byte,c.span_sha,f.tokens FROM section c LEFT JOIN terms f ON f.docid=c.id WHERE c.project=?',(scope.project,)):
    key=(i,start,end)
    if key in found:return False
    found[key]=(l,r,d,k)
   expected={key:(r['line_start'],r['line_end'],r['span_sha'],' '.join(keys(r['text']))) for key,r in sec.items()}
   return found==expected
  except (OSError,ValueError,TypeError,sqlite3.Error):return False
 def score(self,scope,queries):
  if not self.current(scope):return None
  # Query vectors only for a currently valid, complete, explicitly scoped snapshot.
  v=self.model.embed(queries);dense=v@self.vectors.T
  lexical=[]
  for q in queries:
   kt=set(keys(q));lexical.append([len(kt&set(keys(self.sec[k]['text'])))/max(1,len(kt)) for k in self.keys])
  return dense,self.model.np.array(lexical,dtype=self.model.np.float32)
 def rank(self,score,weight,threshold,margin):
  if score is None:return [],[]
  dense,lex=score;mix=weight*dense+(1-weight)*lex;rows=[];metrics=[]
  for q in mix:
   order=self.model.np.argsort(-q,kind='stable');a,b=int(order[0]),int(order[1]);top=float(q[a]);gap=top-float(q[b]);metrics.append([top,gap])
   if top<threshold or gap<margin:return [],metrics
   k=self.keys[a];r=self.sec[k];rows.append({**r,'path':self.scope.manifest[k[0]],'source_sha':self.docs[k[0]]})
  if rows[0]['path']==rows[1]['path']:return [],metrics
  return rows,metrics
def correct(case,result):
 expected=case['expect'];rows=result['citations']
 if not rows:return expected is None
 if expected is None:return False
 return [r['path'] for r in rows]==expected and all(f in r['text'] for f,r in zip(case['facts'],rows))
def accepted_ok(cases,results):
 return {'exact_outcome':sum(correct(c,r) for c,r in zip(cases,results)), 'accepted_pairs':sum(bool(r['citations']) for r in results),'correct_complete_pairs':sum(c['expect'] is not None and correct(c,r) and bool(r['citations']) for c,r in zip(cases,results)),'wrong_accepted_pairs':sum(bool(r['citations']) and not correct(c,r) for c,r in zip(cases,results)),'positive_total':sum(c['expect'] is not None for c in cases),'negative_total':sum(c['expect'] is None for c in cases)}
def rows_summary(cases,results):
 return [{'id':c['id'],'expected':c['expect'],'status':r['status'],'actual':[a['path'] for a in r['citations']],'correct':correct(c,r)} for c,r in zip(cases,results)]
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--assets',type=Path);args=ap.parse_args()
 raw=(HERE/'locked.json').read_bytes();assert sha(raw)==LOCK
 data=json.loads(raw);start_peak=peak();model=Model(args.assets) if args.assets else None
 with tempfile.TemporaryDirectory() as td:
  root=Path(td);ix=Index(root/'index.sqlite');scopes={};caches={}
  try:
   for name,docs in data['projects'].items():
    p=root/name;p.mkdir()
    for path,text in docs.items():
     f=p/path;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(text.encode())
    s=Scope(name,CountReader(p),tuple(docs),True);scopes[name]=s;ix.rebuild(s)
   def scope(c):
    s=scopes[c['project']];return s if c.get('authority',True) else Scope(s.project,s.reader,s.manifest,False)
   def baseline_set(cases):
    out=[];times=[];reads=[]
    for c in cases:
     s=scope(c);s.reader.reset();t=time.perf_counter();r=baseline(ix,s,c['queries']);times.append((time.perf_counter()-t)*1000);reads.append((s.reader.calls,s.reader.size));out.append(r)
    return out,statistics.median(times),sum(x[0] for x in reads),sum(x[1] for x in reads)
   cal=data['calibration'];tests=data['holdout'];cal_b,_,_,_=baseline_set(cal)
   result={'lock_sha256':LOCK,'baseline_calibration':accepted_ok(cal,cal_b),'model_status':'NOT_RUN_CACHED_ASSETS_UNAVAILABLE' if model is None else 'RUN'}
   if model:
    # Fit threshold/margin only on disjoint calibration source corpus.
    s=scopes['calibration'];t=time.perf_counter();caches['calibration']=Cache(ix,s,model);cal_setup=time.perf_counter()-t
    scores=[caches['calibration'].score(scope(c),c['queries']) if c.get('authority',True) else None for c in cal]
    def trial(hyp):
     out=[]
     for c,score in zip(cal,scores):
      rows,_=caches['calibration'].rank(score,*hyp)
      out.append(verify_pair(scope(c),rows) if rows else held('abstain'))
     return accepted_ok(cal,out)
    grid=[(h,trial(h)) for h in GRID]
    safe=[(h,m) for h,m in grid if m['wrong_accepted_pairs']==0]
    best=max(safe,key=lambda z:(z[1]['correct_complete_pairs'],z[0][1],z[0][2],z[0][0])) if safe else ((1.,1.1,1.1),{'correct_complete_pairs':0})
    result['calibration_grid']=[{'weight':h[0],'threshold':h[1],'margin':h[2],**m} for h,m in grid]
    result['chosen']={'weight':best[0][0],'threshold':best[0][1],'margin':best[0][2],**best[1]}
    result['calibration_setup_s']=cal_setup
   # Heldout evidence and query inference begin only after calibration frozen.
   base,ms,reads,bts=baseline_set(tests)
   result['baseline_holdout']={**accepted_ok(tests,base),'median_ms':ms,'file_reads':reads,'source_bytes':bts,'cases':rows_summary(tests,base)}
   if model:
    t=time.perf_counter()
    for name in ('acoustic','greenhouse'):caches[name]=Cache(ix,scopes[name],model)
    result['holdout_setup_s']=time.perf_counter()-t
    outputs=[];times=[];reads=[];bytes_=0;raw=[]
    for c in tests:
     s=scope(c);s.reader.reset();t=time.perf_counter();cache=caches[c['project']]
     score=cache.score(s,c['queries']) if c.get('authority',True) else None
     # Raw rank with no threshold is diagnostic, never returned as authority.
     rr,_=cache.rank(score,1.,-2.,-2.);raw.append(verify_pair(s,rr) if rr else held('abstain'))
     # Measure calibrated path separately; independent evidence check retained.
     s.reader.reset();t=time.perf_counter();score=cache.score(s,c['queries']) if c.get('authority',True) else None
     rows,m=cache.rank(score,*best[0]);r=verify_pair(s,rows) if rows else held('abstain')
     times.append((time.perf_counter()-t)*1000);reads.append(s.reader.calls);bytes_+=s.reader.size;outputs.append(r)
    result['raw_dense_diagnostic']=accepted_ok(tests,raw)
    result['calibrated_holdout']={**accepted_ok(tests,outputs),'median_ms':statistics.median(times),'file_reads':sum(reads),'source_bytes':bytes_,'cases':rows_summary(tests,outputs)}
    # Actual stale/foreign/deleted sources held independent of ranking scores.
    s=scopes['acoustic'];cache=caches['acoustic'];q=tests[0]['queries'];f=s.reader.root/s.manifest[0];old=f.read_bytes();f.write_bytes(old+b'changed');assert cache.score(s,q) is None;f.unlink();assert cache.score(s,q) is None;f.write_bytes(old)
    foreign=Scope(s.project,scopes['greenhouse'].reader,s.manifest,True);assert cache.score(foreign,q) is None
    result.update({'stale_guards':'PASS','load_s':model.load_s,'peak_rss_bytes':peak(),'initial_rss_highwater_bytes':start_peak,'embedding_calls':model.calls,'cache_bytes':sum(c.vectors.nbytes for c in caches.values()),'model_sha256':MODEL,'tokenizer_sha256':TOKENIZER})
   # No changes to any original synthetic file after experiment.
   for name,docs in data['projects'].items():
    for path,text in docs.items():assert (scopes[name].reader.root/path).read_bytes()==text.encode()
   result['status']='HOLD';result['truth_verified']=False;result['execution_authority']=False
   print(json.dumps(result,ensure_ascii=False,indent=2))
  finally:ix.close()
if __name__=='__main__':main()
