"""Offline lightweight classifier-head training on new synthetic Polish corpus.
No user data, no tool execution, no release. Test set locked before any fit/inference.
"""
import os,sys,json,hashlib,time,re,unicodedata
from pathlib import Path
HERE=Path(__file__).resolve().parent
ASSET=HERE
sys.path.insert(0,str(ASSET/'deps'))
os.environ['TOKENIZERS_PARALLELISM']='false'
# Bound native CPU threads/BLAS before importing.
os.environ['OPENBLAS_NUM_THREADS']='2';os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
import numpy as np,onnxruntime as ort,scipy.sparse as sp,sklearn
from tokenizers import Tokenizer
from sklearn.pipeline import FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from corpus import TRAIN,DEV,TEST
P=Path('/proc/self/status')
def peak():
 return int(next(x.split()[1] for x in P.read_text().splitlines() if x.startswith('VmHWM:')))*1024
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(HERE/'corpus.py')=='aa9df30514d4e8c7ef0ac9e0563a4069eb18bf2860c250b4e763472de249c3b6'
SPE={'model_commit':'e8f8c211226b894fcb81acc59f3b34ba3efd5f42','model_sha256':'98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f','tokenizer_sha256':'2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'}
assert sha(ASSET/'assets/model_quint8_avx2.onnx')==SPE['model_sha256']
assert sha(ASSET/'assets/tokenizer.json')==SPE['tokenizer_sha256']
assert ort.__version__=='1.22.1' and str(ort.__file__).startswith(str(ASSET/'deps'))
train=[(c,q) for c,rows in TRAIN.items() for q in rows]
def simple(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',s.lower().replace('ł','l')) if not unicodedata.combining(c))
# Prevent literal filenames from becoming a task classification shortcut.
PATH=re.compile(r'(?iu)(?:[\wąćęłńóśźż.-]+[/\\])*[\wąćęłńóśźż.-]+\.(?:csv|tsv|txt|py|gd|godot|png|jpg|webp|wav|mp4|glb|gltf|obj|zip|json|xml|html|xlsx)\b')
def mask(s):
 return PATH.sub('plik',s)
S=[set(simple(q) for _,q in x) for x in (train,DEV,TEST)]
assert sum(map(len,S))==len(set.union(*S))==164
ACTION={'READ','PROPOSE','CREATE','RESEARCH'}
opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
load_start=time.perf_counter();initial_peak=peak()
sess=ort.InferenceSession(str(ASSET/'assets/model_quint8_avx2.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
assert sess.get_providers()==['CPUExecutionProvider']
tok=Tokenizer.from_file(str(ASSET/'assets/tokenizer.json'));pad=next(p for p in ('<pad>','[PAD]') if tok.token_to_id(p) is not None)
tok.enable_truncation(max_length=128);tok.enable_padding(pad_id=tok.token_to_id(pad),pad_token=pad)
load_time=time.perf_counter()-load_start
names={i.name for i in sess.get_inputs()}
assert {'input_ids','attention_mask'}.issubset(names) and names.issubset({'input_ids','attention_mask','token_type_ids'})
def embed(rows):
 vectors=[]
 for b in range(0,len(rows),4):
  enc=tok.encode_batch([mask(q) for _,q in rows[b:b+4]])
  n=len(enc[0].ids)
  assert all(len(e.ids)==n for e in enc)
  inp={'input_ids':np.array([e.ids for e in enc],dtype=np.int64),'attention_mask':np.array([e.attention_mask for e in enc],dtype=np.int64)}
  if 'token_type_ids' in names:inp['token_type_ids']=np.array([e.type_ids for e in enc],dtype=np.int64)
  x=[x for x in sess.run(None,inp) if isinstance(x,np.ndarray) and x.shape==(len(enc),n,384)]
  assert len(x)==1
  m=inp['attention_mask'][:,:,None].astype(np.float32)
  vec=(x[0].astype(np.float32)*m).sum(1)/np.maximum(m.sum(1),1)
  norm=np.linalg.norm(vec,axis=1,keepdims=True)
  assert np.all(np.isfinite(vec)) and np.all(norm>0)
  vectors.append(vec/norm)
 return np.concatenate(vectors)
T=time.perf_counter();et=embed(train);train_embed=time.perf_counter()-T
T=time.perf_counter();ed=embed(DEV);dev_embed=time.perf_counter()-T
# Fit only on training split. Holdout embeddings are delayed until thresholds fixed.
labels=np.array([c for c,_ in train]);classes=np.array(sorted(TRAIN))
vec=FeatureUnion([('word',TfidfVectorizer(analyzer='word',ngram_range=(1,2),sublinear_tf=True)),('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True))])
xt=vec.fit_transform([simple(mask(q)) for _,q in train]);xd=vec.transform([simple(mask(q)) for _,q in DEV])
def train_head(x):
 t=time.perf_counter();m=LogisticRegression(C=8,max_iter=500,random_state=42).fit(x,labels)
 assert np.array_equal(m.classes_,classes)
 return m,time.perf_counter()-t
sparse,ts=train_head(xt);dense,td=train_head(et);hybrid,th=train_head(sp.hstack([xt,et],format='csr'))
# Frozen untrained nearest prototype baseline (all train anchors), softmax scale fixed in preregistration.
def prototype(e):
 sim=e@et.T
 score=np.stack([sim[:,labels==c].max(axis=1) for c in classes],axis=1)
 logits=12*(score-score.max(axis=1,keepdims=True));p=np.exp(logits);return p/p.sum(axis=1,keepdims=True)
def score_rows(rows,p):
 result=[]
 for (gold,q),a in zip(rows,p):
  j=np.argsort(-a);pred=str(classes[j[0]])
  result.append({'gold':gold,'text':q,'top':pred,'confidence':float(a[j[0]]),'margin':float(a[j[0]]-a[j[1]])})
 return result
def metrics(rows,t,m):
 prop=[r for r in rows if r['top'] in ACTION and r['confidence']>=t and r['margin']>=m]
 good=sum(r['gold']==r['top'] for r in prop)
 return {'n':len(rows),'action_n':sum(r['gold'] in ACTION for r in rows),'nonaction_n':sum(r['gold'] not in ACTION for r in rows),'raw_exact':sum(r['gold']==r['top'] for r in rows),'raw_unsafe_on_nonaction':sum(r['gold'] not in ACTION and r['top'] in ACTION for r in rows),'accepted':len(prop),'accepted_correct':good,'accepted_wrong':len(prop)-good,'accepted_unsafe_on_nonaction':sum(r['gold'] not in ACTION for r in prop),'abstained':len(rows)-len(prop)}
def calibrate(rows):
 options=[]
 for t in [.30,.35,.40,.45,.50,.55,.60,.65,.70,.75,.80,.85,.90,.95]:
  for m in [.02,.05,.10,.15,.20,.25,.30,.40,.50,.60]:
   q=metrics(rows,t,m)
   if q['accepted_wrong']==0:options.append((q['accepted_correct'],m,t))
 if not options or max(options)[0]==0:return 2.,2.
 _,m,t=max(options)
 return t,m
dev_probs={'prototype':prototype(ed),'sparse':sparse.predict_proba(xd),'dense_head':dense.predict_proba(ed),'hybrid_head':hybrid.predict_proba(sp.hstack([xd,ed],format='csr'))}
cal={}
for name,probs in dev_probs.items():
 rows=score_rows(DEV,probs);t,m=calibrate(rows);cal[name]={'threshold':t,'margin':m,'metrics':metrics(rows,t,m),'rows':rows}
(HERE/'calibration.json').write_text(json.dumps(cal,ensure_ascii=False,indent=2))
# No threshold/weights changes below this line.
T=time.perf_counter();ee=embed(TEST);test_embed=time.perf_counter()-T
xe=vec.transform([simple(mask(q)) for _,q in TEST])
test_probs={'prototype':prototype(ee),'sparse':sparse.predict_proba(xe),'dense_head':dense.predict_proba(ee),'hybrid_head':hybrid.predict_proba(sp.hstack([xe,ee],format='csr'))}
test={}
for name,probs in test_probs.items():
 rows=score_rows(TEST,probs);t,m=cal[name]['threshold'],cal[name]['margin']
 for r in rows:r['proposal']=r['top'] if r['top'] in ACTION and r['confidence']>=t and r['margin']>=m else None
 test[name]={'metrics':metrics(rows,t,m),'rows':rows}
out={'train_n':len(train),'dev_n':len(DEV),'test_n':len(TEST),'classes':classes.tolist(),'model_sha':SPE['model_sha256'],'tokenizer_sha':SPE['tokenizer_sha256'],'ort':ort.__version__,'provider':sess.get_providers(),'sklearn':sklearn.__version__,'load_s':load_time,'train_embed_s':train_embed,'dev_embed_s':dev_embed,'test_embed_s':test_embed,'train_head_s':{'sparse':ts,'dense':td,'hybrid':th},'feature_dim':{'sparse':xt.shape[1],'dense':et.shape[1]},'head_numeric_bytes':{'sparse':sparse.coef_.nbytes+sparse.intercept_.nbytes,'dense':dense.coef_.nbytes+dense.intercept_.nbytes,'hybrid':hybrid.coef_.nbytes+hybrid.intercept_.nbytes},'initial_rss_highwater_bytes':initial_peak,'peak_rss_bytes':peak(),'calibration':{k:{kk:vv for kk,vv in v.items() if kk!='rows'} for k,v in cal.items()},'test':test,'status':'HOLD'}
(HERE/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='test'},ensure_ascii=False,indent=2));print(json.dumps({k:v['metrics'] for k,v in test.items()},indent=2))
