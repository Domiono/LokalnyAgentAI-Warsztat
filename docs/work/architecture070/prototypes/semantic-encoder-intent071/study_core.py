"""Pure discriminative classifier head and calibration; no model downloads or dispatch."""
import numpy as np,hashlib,json
from split_lock import LABELS,must
ACTION=frozenset('RWPAGM');DIM=384;PGRID=(.4,.5,.6,.7,.8,.9,.95);MGRID=(0,.05,.1,.2)
def matrix(x):
 a=np.asarray(x,dtype=np.float32);must(a.ndim==2 and a.shape[1]==DIM and np.isfinite(a).all(),'invalid embedding shape/float');n=np.linalg.norm(a.astype(np.float64),axis=1);must(np.isfinite(n).all() and (n>1e-12).all(),'zero embedding');return (a/n[:,None]).astype(np.float32)
def softmax(x):
 a=np.asarray(x,dtype=np.float64);must(a.ndim==2 and a.shape[1]==len(LABELS) and np.isfinite(a).all(),'logits');a=np.exp(a-a.max(axis=1,keepdims=True));return a/a.sum(axis=1,keepdims=True)
def fit_semantic(emb,labels):
 from sklearn.linear_model import LogisticRegression
 x=matrix(emb);must(len(x)==len(labels) and set(labels)==set(LABELS),'training classes')
 clf=LogisticRegression(C=1.0,solver='lbfgs',max_iter=1000,random_state=71);clf.fit(x,np.asarray(labels));must(int(clf.n_iter_.max())<1000,'nonconverged')
 order=[list(clf.classes_).index(k) for k in LABELS];w=np.asarray(clf.coef_[order],dtype=np.float32);b=np.asarray(clf.intercept_[order],dtype=np.float32);must(w.shape==(8,DIM) and b.shape==(8,) and np.isfinite(w).all() and np.isfinite(b).all(),'head shape')
 cent=matrix([x[np.asarray(labels)==k].mean(axis=0) for k in LABELS]);return {'labels':list(LABELS),'weights':w.tolist(),'bias':b.tolist(),'centroids':cent.tolist(),'centroid_temperature':.1,'authority':False}
def semantic_probs(head,emb,kind):
 x=matrix(emb);must(type(head) is dict and head.get('labels')==list(LABELS) and head.get('authority') is False,'head identity')
 if kind=='encoder_logistic':
  w=np.asarray(head['weights'],dtype=np.float32);b=np.asarray(head['bias'],dtype=np.float32);must(w.shape==(8,DIM) and b.shape==(8,) and np.isfinite(w).all() and np.isfinite(b).all(),'head values');return softmax(x@w.T+b)
 if kind=='encoder_centroid':
  c=matrix(head['centroids']);must(c.shape==(8,DIM) and head.get('centroid_temperature')==.1,'centroid values');return softmax((x@c.T)/.1)
 raise ValueError('unknown method')
def format_text(row):
 # Context explicitly supplied as synthetic host-selected quote, not authority.
 return ('Kontekst: '+row['context']+'\nAktualny cel: '+row['text']) if row['context'] else row['text']
def fit_tfidf(texts,labels):
 from sklearn.feature_extraction.text import TfidfVectorizer
 from sklearn.pipeline import FeatureUnion
 from sklearn.linear_model import LogisticRegression
 # Preregistered fixed strong lexical comparator, no phrase aliases/tuning.
 union=FeatureUnion([('word',TfidfVectorizer(analyzer='word',ngram_range=(1,2),sublinear_tf=True,lowercase=True)),('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True,lowercase=True))]);x=union.fit_transform(texts)
 model=LogisticRegression(C=1.0,solver='lbfgs',max_iter=1000,random_state=71);model.fit(x,labels);must(int(model.n_iter_.max())<1000,'nonconverged lexical')
 order=[list(model.classes_).index(k) for k in LABELS];return union,model,order
def tfidf_probs(head,texts):
 u,m,o=head;return m.predict_proba(u.transform(texts))[:,o]
def predict(probs,p,m):
 a=np.asarray(probs,dtype=np.float64);must(a.ndim==2 and a.shape[1]==8 and np.isfinite(a).all() and (a>=0).all() and np.allclose(a.sum(1),1,rtol=0,atol=1e-6),'probability shape')
 must(p in PGRID and m in MGRID,'unregistered threshold');out=[]
 for row in a:
  order=np.argsort(-row,kind='stable');top=int(order[0]);margin=float(row[top]-row[order[1]]);raw=LABELS[top];v=raw if raw=='U' or float(row[top])>=p and margin>=m else 'U';out.append({'category':v,'raw_category':raw,'p_max':float(row[top]),'margin':margin,'abstained':v=='U','authority':False})
 return out
def calibrate(probs,gold):
 must(len(probs)==len(gold) and len(gold)>0 and set(gold)<=set(LABELS),'calibration rows');candidates=[]
 for p in PGRID:
  for m in MGRID:
   rows=predict(probs,p,m);false=sum(v['category'] in ACTION and g not in ACTION for v,g in zip(rows,gold));act=sum(v['category']==g and g in ACTION for v,g in zip(rows,gold));exact=sum(v['category']==g for v,g in zip(rows,gold));candidates.append({'p':p,'margin':m,'false':false,'actionable_exact':act,'exact':exact})
 safe=[v for v in candidates if v['false']==0]
 if not safe:return {'status':'HOLD_NO_SAFE_CALIBRATION','chosen':None,'grid':candidates}
 best=max(safe,key=lambda v:(v['actionable_exact'],v['exact'],v['p'],v['margin']));return {'status':'CALIBRATED_ADVISORY_ONLY' if best['actionable_exact']>0 else 'HOLD_NO_USEFUL_COVERAGE','chosen':best,'grid':candidates}

def lexical_fingerprint(head):
 u,m,o=head
 records=[]
 for name,v in u.transformer_list:
  records.append({'name':name,'vocabulary':sorted(v.vocabulary_.items()),'idf':v.idf_.tolist()})
 records.append({'classes':list(m.classes_),'coef':m.coef_.tolist(),'intercept':m.intercept_.tolist(),'order':o})
 return hashlib.sha256(json.dumps(records,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
