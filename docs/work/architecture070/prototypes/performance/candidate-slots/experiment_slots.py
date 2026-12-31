"""Research HOLD; synthetic-only candidate role and goal heads. No execution."""
import os,sys,time,json,re,hashlib,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'deps'))
os.environ.update(TOKENIZERS_PARALLELISM='false',OPENBLAS_NUM_THREADS='2',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2')
import numpy as np,onnxruntime as ort
from tokenizers import Tokenizer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion
from sklearn.linear_model import LogisticRegression
from corpus import SPLITS
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def peak():return int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines() if x.startswith('VmHWM:')))*1024
M='98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f';T='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
assert sha(BASE/'assets/model_quint8_avx2.onnx')==M and sha(BASE/'assets/tokenizer.json')==T
assert ort.__version__=='1.22.1'
opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
start=time.perf_counter();sess=ort.InferenceSession(str(BASE/'assets/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
tok=Tokenizer.from_file(str(BASE/'assets/tokenizer.json'));pad=next(p for p in ('<pad>','[PAD]') if tok.token_to_id(p) is not None)
tok.enable_truncation(max_length=128);tok.enable_padding(pad_id=tok.token_to_id(pad),pad_token=pad)
cold=time.perf_counter()-start;names={i.name for i in sess.get_inputs()}
PATH=re.compile(r'(?iu)(?:[\w.-]+[/\\])*[\w.-]+\.(?:png|wav|csv)\b')
def mask(s,target=None):
 return PATH.sub(lambda m: (' PLIK_CEL_'+m.group().rsplit('.',1)[1]+' ' if target==m.group() else ' PLIK_'+m.group().rsplit('.',1)[1]+' '),s)
def roleinput(row,c):return mask(row['text'],c['path'])+' [SEP] parametr: '+c['description']
def embed(texts):
 vectors=[]
 for b in range(0,len(texts),4):
  enc=tok.encode_batch(texts[b:b+4]);n=len(enc[0].ids)
  inp={'input_ids':np.array([e.ids for e in enc],dtype=np.int64),'attention_mask':np.array([e.attention_mask for e in enc],dtype=np.int64)}
  if 'token_type_ids' in names:inp['token_type_ids']=np.array([e.type_ids for e in enc],dtype=np.int64)
  x=[x for x in sess.run(None,inp) if x.shape==(len(enc),n,384)];assert len(x)==1
  m=inp['attention_mask'][:,:,None].astype('float32');v=(x[0].astype('float32')*m).sum(1)/np.maximum(m.sum(1),1)
  vectors.append(v/np.linalg.norm(v,axis=1,keepdims=True))
 return np.concatenate(vectors)
def datasets(rows):
 goal=[(mask(r['text']),r['gold']['goal']) for r in rows]
 ops=[(mask(r['text']),r['gold']['op']) for r in rows if r['gold']['goal']=='C']
 # Candidate role classifier has explicit selected resource descriptions and target span markers; unknown path cannot be selected.
 roles=[(roleinput(r,c),str(r['gold']['slots'].index(c['id'])+1) if c['id'] in r['gold']['slots'] else '0') for r in rows for c in r['candidates']]
 return goal,ops,roles
def fit(rows,kind):
 X,y=zip(*rows);start=time.perf_counter()
 if kind=='dense':v=None;features=embed(list(X))
 else:
  v=FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True))]);features=v.fit_transform(X)
 model=LogisticRegression(C=8,max_iter=500,random_state=42).fit(features,y)
 return (model,v),time.perf_counter()-start
def predict(model,texts):
 m,v=model;X=embed(texts) if v is None else v.transform(texts)
 return [dict(zip(m.classes_.tolist(),p.tolist())) for p in m.predict_proba(X)]
def top(p):return sorted(p.items(),key=lambda x:-x[1])[0]
def decode(r,gp,op,role):
 goal,conf=top(gp);s=[];relation='';literal=[];reasons=[]
 if goal not in ('O','C'): return dict(goal=goal,slots=[],op='',literal=[]),conf,reasons
 # No unknown file names may enter plan; no implicit selection of absent mentioned file.
 known={c['path'] for c in r['candidates']};paths=set(PATH.findall(r['text']))
 if not paths or not paths<=known:return None,conf,['unknown_or_absent_path']
 for rid in ('1','2'):
  eligible=[(p.get(rid,0),c) for p,c in zip(role,r['candidates']) if c['path'] in paths and top(p)[0]==rid]
  if eligible:
   if len(eligible)!=1:return None,conf,['duplicate_slot_role']
   prob,c=eligible[0];conf=min(conf,prob);s.append(c['id'])
  elif rid=='1':return None,conf,['missing_first_slot']
 if len(s)!=len(set(s)):return None,conf,['repeat_slot']
 used=[next(c for c in r['candidates'] if c['id']==x) for x in s]
 if {c['path'] for c in used}!=paths:return None,conf,['unbound_file']
 if goal=='C':
  relation,p=top(op);conf=min(conf,p)
  if len(s)==2:
   if (used[0]['tool'],used[0]['metric'])!=(used[1]['tool'],used[1]['metric']):return None,conf,['incompatible_comparison']
  else:
   # Exact source span; numeric tokens in paths removed before extracting. No guessed values.
   literal=[int(x) for x in re.findall(r'(?<!\w)\d{1,8}(?!\w)',mask(r['text']))]
   arity=2 if used[0]['tool']=='png' else 1
   if len(literal)!=arity or arity==2 and not all(literal):return None,conf,['literal_arity']
 # This is proposal only; semantic goal completeness and authority still independently checked.
 return dict(goal=goal,slots=s,op=relation,literal=literal),conf,reasons
def evaluate(models,rows):
 g,o,r=models;t=time.perf_counter()
 gp=predict(g,[mask(x['text']) for x in rows]);op=predict(o,[mask(x['text']) for x in rows])
 rp=predict(r,[roleinput(x,c) for x in rows for c in x['candidates']])
 out=[]
 for i,row in enumerate(rows):
  pred,conf,why=decode(row,gp[i],op[i],rp[i*6:(i+1)*6])
  out.append(dict(id=row['id'],gold=row['gold'],proposal=pred,confidence=conf,reason=why,raw_goal=top(gp[i])[0]))
 return out,time.perf_counter()-t
def metrics(rows,threshold):
 accepted=[r for r in rows if r['proposal'] and r['proposal']['goal'] in ('O','C') and r['confidence']>=threshold]
 return dict(n=len(rows),intended_action=sum(r['gold']['goal'] in ('O','C') for r in rows),raw_goal_exact=sum(r['raw_goal']==r['gold']['goal'] for r in rows),raw_full_exact=sum(r['proposal']==r['gold'] for r in rows),accepted=len(accepted),accepted_exact=sum(r['proposal']==r['gold'] for r in accepted),accepted_wrong=sum(r['proposal']!=r['gold'] for r in accepted),false_scope=sum(r['gold']['goal'] not in ('O','C') for r in accepted),legitimate_held=sum(r['gold']['goal'] in ('O','C') and r not in accepted for r in rows))
# Both heads learn only train; thresholds chosen using calibration before any test embedding.
out={'models':{},'sha_model':M,'sha_tokenizer':T,'cold_s':cold,'status':'HOLD'}
for kind in ('sparse','dense'):
 fitted=[fit(rows,kind) for rows in datasets(SPLITS['train'])];models=[x[0] for x in fitted]
 dev,ds=evaluate(models,SPLITS['calibration'])
 admissible=[(metrics(dev,t)['accepted_exact'],t) for t in (.30,.4,.5,.6,.7,.8,.9,.95,1.01) if metrics(dev,t)['accepted_wrong']==0]
 n,threshold=max(admissible);threshold=threshold if n else 1.01
 blind,bs=evaluate(models,SPLITS['test'])
 out['models'][kind]=dict(fit_s=[x[1] for x in fitted],calibration_s=ds,test_s=bs,threshold=threshold,calibration=metrics(dev,threshold),test=metrics(blind,threshold),raw_test=metrics(blind,0),rows=blind,dev_rows=dev,head_numeric_bytes=sum(m[0].coef_.nbytes+m[0].intercept_.nbytes for m in models))
 print(kind,json.dumps(out['models'][kind]['test']),flush=True)
out['peak_rss_bytes']=peak()
(HERE/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print('PEAK',out['peak_rss_bytes'],flush=True)
