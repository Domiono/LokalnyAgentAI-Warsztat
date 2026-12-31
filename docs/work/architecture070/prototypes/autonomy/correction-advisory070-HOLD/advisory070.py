"""Tiny actual local TF-IDF advisory, no permission to dispatch/cancel."""
import time
from sklearn.pipeline import FeatureUnion,Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from intent_data070 import TRAIN,HOLDOUT
class Advisor:
    def __init__(self):
        x=[];y=[]
        for role,rows in TRAIN.items():
            x.extend(rows);y.extend([role]*len(rows))
        assert not {s.casefold() for s in x}&{s.casefold() for _,s in HOLDOUT}
        self.model=Pipeline([('features',FeatureUnion([('word',TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True)),('char',TfidfVectorizer(analyzer='char_wb',ngram_range=(2,5),sublinear_tf=True))])),('rank',LogisticRegression(max_iter=1000,random_state=7))])
        start=time.monotonic();self.model.fit(x,y);self.fit_s=time.monotonic()-start
        self.training_count=len(x)
    def suggest(self,text):
        if not isinstance(text,str) or not 1<=len(text)<=1000:return {'role':'hold','confidence':0.0,'margin':0.0}
        p=self.model.predict_proba([text])[0];order=p.argsort()[::-1];best,second=order[:2]
        return {'role':str(self.model.classes_[best]),'confidence':float(p[best]),'margin':float(p[best]-p[second])}
def benchmark():
    import json
    a=Advisor();t=time.monotonic();rows=[]
    for expected,text in HOLDOUT:
        ranking=a.suggest(text);rows.append({'text':text,'expected':expected,**ranking,'correct':expected==ranking['role']})
    summary={'train':a.training_count,'holdout':len(rows),'raw_correct':sum(r['correct'] for r in rows),'false_cancel':sum(r['role']=='cancel' and r['expected']!='cancel' for r in rows),'cancel_correct':sum(r['role']==r['expected']=='cancel' for r in rows),'cancel_total':sum(r['expected']=='cancel' for r in rows),'fit_s':a.fit_s,'inference_s':time.monotonic()-t,'authority':'none'}
    with open('advisory-benchmark.json','w',encoding='utf-8') as f:json.dump({'summary':summary,'cases':rows},f,ensure_ascii=False,indent=2)
    print(summary)
if __name__=='__main__':benchmark()
