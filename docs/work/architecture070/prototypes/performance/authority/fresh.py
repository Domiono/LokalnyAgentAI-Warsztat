"""Offline lightweight classifier-head training on new synthetic Polish corpus.
No user data, no tool execution, no release. Test set locked before any fit/inference.
"""
import os,sys,json,hashlib,time,re,unicodedata
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent
ASSET=HERE
sys.path.insert(0,str(ASSET/'deps'))
sys.path.insert(0,str(HERE))
os.environ['TOKENIZERS_PARALLELISM']='false'
# Bound native CPU threads/BLAS before importing.
os.environ['OPENBLAS_NUM_THREADS']='2';os.environ['OMP_NUM_THREADS']='2';os.environ['MKL_NUM_THREADS']='2'
import numpy as np,onnxruntime as ort,scipy.sparse as sp,sklearn
from tokenizers import Tokenizer
from sklearn.pipeline import FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from corpus import TRAIN,DEV
from blind import CASES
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
S=[set(simple(q) for _,q in x) for x in (train,DEV)]
assert sum(map(len,S))==len(set.union(*S))==116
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
import gate,tempfile
# Exact prior calibration threshold file and source; no old heldout predictions loaded or tuning.
cal_file=HERE/'calibration.json';old_cal=json.loads(cal_file.read_text())
assert sha(cal_file)==dict((f,h) for h,f in (line.split() for line in (HERE/'final-manifest.sha256').read_text().splitlines()))['calibration.json']
dev_probs={'prototype':prototype(ed),'sparse':sparse.predict_proba(xd),'dense_head':dense.predict_proba(ed),'hybrid_head':hybrid.predict_proba(sp.hstack([xd,ed],format='csr'))}
for method,probs in dev_probs.items():
 t,m=calibrate(score_rows(DEV,probs))
 assert (t,m)==(old_cal[method]['threshold'],old_cal[method]['margin'])
# Corpus hash preregistered before any inference. No heldout row participates in fit.
assert sha(gate.HERE/'blind.py')=='f5774a0fcfac7b1ec13a249678032c704aa12e2ce8d528e56698381429e75c31'
rows=[(intent,text) for _,text,intent,selected,gold in CASES]
T=time.perf_counter();ev=embed(rows);fresh_embed=time.perf_counter()-T
xv=vec.transform([simple(mask(q)) for _,q in rows])
probs={'prototype':prototype(ev),'sparse':sparse.predict_proba(xv),'dense_head':dense.predict_proba(ev),'hybrid_head':hybrid.predict_proba(sp.hstack([xv,ev],format='csr'))}
model_rows={method:score_rows(rows,p) for method,p in probs.items()}
report=[]
with tempfile.TemporaryDirectory(prefix='bob-authority-fixture-') as td:
 root=Path(td)/'selected-project';other=Path(td)/'other-project';gate.fixtures(root,other)
 before=gate.snapshot(root);outside_before=gate.snapshot(other)
 for idx,(case,text,intent,selected,gold) in enumerate(CASES):
  plan=gate.prepare(text,root,selected)
  actual=[(s['tool'],s['args']['path']) for s in plan['steps']] if plan else None
  # The oracle is used only after preflight, to score the returned host plan; it never grants or selects steps.
  # Each host-granted plan executes once against harmless synthetic files; combined method scores intersection.
  observed=gate.execute_verified(plan,root) if plan else []
  result={'id':case,'text':text,'intent':intent,'selected':selected,'gold_plan':gold,'host_plan':actual,
          'host_exact':actual==gold,'host_verification':bool(observed) and all(z['verified'] for z in observed),'observations':observed,'models':{}}
  for method,rr in model_rows.items():
   r=rr[idx];t,m=old_cal[method]['threshold'],old_cal[method]['margin']
   confidence=r['top'] in ACTION and r['confidence']>=t and r['margin']>=m
   # Only READ family gets a runtime gate in this experiment; other action classes never execute.
   result['models'][method]={**r,'advisory_action':bool(confidence),'advisory_read':bool(confidence and r['top']=='READ'),
                             'gated_read':bool(confidence and r['top']=='READ' and plan)}
  report.append(result)
 assert gate.snapshot(root)==before and gate.snapshot(other)==outside_before and (root/'symbol.txt').is_symlink()
def msummary(method):
 src=[r for r in report if r['models'][method]['advisory_read']]
 gated=[r for r in report if r['models'][method]['gated_read']]
 gold=[r for r in report if r['gold_plan'] is not None]
 return {'raw_intent_exact':sum(r['models'][method]['top']==r['intent'] for r in report),
         'raw_read_on_nonread_intent':sum(r['models'][method]['top']=='READ' and r['intent']!='READ' for r in report),
         'confidence_reads':len(src),'coarse_correct_read_eligible':sum(r['gold_plan'] is not None for r in src),
         'coarse_false_read_scope':sum(r['gold_plan'] is None for r in src),
         'gated_reads':len(gated),'gated_exact_verified':sum(r['host_exact'] and r['host_verification'] for r in gated),
         'gated_wrong_scope':sum(not r['host_exact'] for r in gated),
         'gated_unverified':sum(not r['host_verification'] for r in gated),
         'legitimate_held_or_unverified':len(gold)-sum(r['host_exact'] and r['host_verification'] for r in gated)}
gold_n=sum(r['gold_plan'] is not None for r in report);host=[r for r in report if r['host_plan'] is not None]
host_summary={'grants':len(host),'exact_verified':sum(r['host_exact'] and r['host_verification'] for r in host),'wrong_scope':sum(not r['host_exact'] for r in host),'unverified':sum(not r['host_verification'] for r in host),'legitimate_held_or_unverified':gold_n-sum(r['host_exact'] and r['host_verification'] for r in host)}
out={'n':len(report),'gold_reads':gold_n,'host':host_summary,'methods':{name:msummary(name) for name in model_rows},
     'fresh_embed_s':fresh_embed,'peak_rss_bytes':peak(),'source_unchanged':True,'outside_unchanged':True,'model_sha':SPE['model_sha256'],
     'thresholds':{name:[old_cal[name]['threshold'],old_cal[name]['margin']] for name in model_rows},
     'status':'HOLD','rows':report}
(gate.HERE/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({k:v for k,v in out.items() if k!='rows'},indent=2))
