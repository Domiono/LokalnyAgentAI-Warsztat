"""Synthetic numeric and contract tests only; no real held-out gold or model."""
import unittest,pathlib,tempfile,json,hashlib,copy,math
import numpy as np
from study_core import LABELS,ACTION,fit_semantic,semantic_probs,fit_tfidf,tfidf_probs,calibrate,predict,lexical_fingerprint,matrix
from split_lock import read_blind,read_gold,compare,digest,Hold
from encode_local import pin,GRAPH_BYTES,GRAPH_SHA
from score_external import score,METHODS
D=pathlib.Path(__file__).parent
def put(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n');return p
def synthetic(split,labels):
 return [{'id':f'{split}-{i}','group_id':f'{split}-group-{i}','context':'','text':f'TEST {split} {i}','domain':split} for i in range(len(labels))],[{'id':f'{split}-{i}','category':v} for i,v in enumerate(labels)]
class Tests(unittest.TestCase):
 def test_actual_synthetic_logistic_and_calibration(self):
  rng=np.random.default_rng(71);y=[k for k in LABELS for _ in range(30)];x=[]
  for k in y:
   v=rng.normal(0,.01,384);v[LABELS.index(k)]=1;x.append(v)
  h=fit_semantic(x,y);self.assertEqual(np.array(h['weights']).shape,(8,384));self.assertFalse(h['authority'])
  cy=[k for k in LABELS for _ in range(10)];cx=[]
  for k in cy:
   v=rng.normal(0,.01,384);v[LABELS.index(k)]=1;cx.append(v)
  for kind in ('encoder_logistic','encoder_centroid'):
   p=semantic_probs(h,cx,kind);cal=calibrate(p,cy);self.assertEqual(cal['status'],'CALIBRATED_ADVISORY_ONLY');q=cal['chosen'];self.assertEqual(q['false'],0);self.assertEqual(q['actionable_exact'],60);self.assertEqual([r['category'] for r in predict(p,q['p'],q['margin'])],cy)
  w=np.asarray(h['weights'],np.float32);b=np.asarray(h['bias'],np.float32);z=matrix([cx[0]])[0];scalar=[sum(float(a)*float(b0) for a,b0 in zip(row,z))+float(v) for row,v in zip(w,b)];self.assertTrue(np.allclose(scalar,w@z+b,atol=1e-6))
  with self.assertRaises(Hold):matrix([[0]*384])
  with self.assertRaises(Hold):matrix([[math.nan]*384])
  # Confidence rejection cannot become a success by abstaining on all actions.
  probs=np.full((8,8),1/8);cal=calibrate(probs,list(LABELS));self.assertEqual(cal['status'],'HOLD_NO_USEFUL_COVERAGE')
 def test_actual_synthetic_lexical(self):
  # Nonnatural tokens are deliberate numeric/algebra QA, not model quality data.
  y=[k for k in LABELS for _ in range(30)];texts=[f' marker{LABELS.index(k)} marker{LABELS.index(k)} token_{i}' for i,k in enumerate(y)];h=fit_tfidf(texts,y);f=lexical_fingerprint(h);cy=[k for k in LABELS for _ in range(10)];p=tfidf_probs(h,[f'marker{LABELS.index(k)} marker{LABELS.index(k)} unseen' for k in cy]);cal=calibrate(p,cy);self.assertEqual(cal['chosen']['false'],0);self.assertGreater(cal['chosen']['actionable_exact'],0);self.assertEqual(lexical_fingerprint(h),f)
 def test_train_exact_and_leakage_contract(self):
  b=D/'data/train-blind.json';g=D/'data/train-gold.json';self.assertEqual(digest(b),'149dc766e6f32bb82c1168658426f25af04a6ac1a59b32b074c640853b5f7ba5');self.assertEqual(digest(g),'37069cedb99b80c885c8746784a5c7e454b8a885c2555c3103e9b1d28ecc075c');r=read_blind(b);self.assertEqual(len(read_gold(g,r)),240)
  self.assertEqual(compare({'text':'Zrób, test!','context':''},{'text':'zrób test','context':''})[0],'exact');self.assertIsNotNone(compare({'text':'Przygotuj niezwykle złożony przykład projektu wspólnego','context':''},{'text':'Przygotuj niezwykle złożony przykład projektu wspólnego!','context':''}))
  with tempfile.TemporaryDirectory() as t:
   p=pathlib.Path(t)/'fake';p.write_text('fake');self.assertRaises(Hold,pin,p,GRAPH_BYTES,GRAPH_SHA)
 def test_root_external_score_synthetic_no_measurement(self):
  with tempfile.TemporaryDirectory() as t:
   P=pathlib.Path(t);lock={'status':'ROOT_REVIEWED_SPLITS_AND_RUNTIME','splits':{},'runtime':{'synthetic':'0'},'runtime_wheels_sha256':'test-only','authority':False};paths={}
   for split,labels in [('train',[k for k in LABELS for _ in range(30)]),('calibration',[k for k in LABELS for _ in range(10)]),('final',[k for k in LABELS for _ in range(15)]),('ood',['U']*48)]:
    b,g=synthetic(split,labels);bp=put(P/(split+'-blind.json'),b);gp=put(P/(split+'-gold.json'),g);paths[split]=(bp,gp,b,g);lock['splits'][split]={'blind_sha256':digest(bp),'gold_sha256':digest(gp)}
   lp=put(P/'lock.json',lock);h=put(P/'semantic-head.json',{'synthetic':True});fit={'status':'TRAIN_CAL_FROZEN','head_sha256':digest(h),'lock_sha256':digest(lp),'runtime':lock['runtime'],'runtime_wheels_sha256':'test-only','calibration':{k:{'status':'CALIBRATED_ADVISORY_ONLY','chosen':{'p':.5,'margin':.1}} for k in METHODS},'authority':False}
   for k in ('train','calibration'):
    fit[k+'_blind_sha256']=lock['splits'][k]['blind_sha256'];fit[k+'_gold_sha256']=lock['splits'][k]['gold_sha256']
   calb,calg,calrows,calgold=paths['calibration'];probs=[]
   for v in calgold:
    row=[.01]*8;row[LABELS.index(v['category'])]=.93;probs.append(row)
   cp=put(P/'calibration-proof.json',{'ids':[r['id'] for r in calrows],'blind_sha256':digest(calb),'probabilities':{k:probs for k in METHODS},'authority':False});fit['calibration_proof_sha256']=digest(cp);fit['calibration']={k:calibrate(probs,[r['category'] for r in calgold]) for k in METHODS};f=put(P/'fit-receipt.json',fit)
   for k in ('final','ood'):
    bp,gp,b,g=paths[k];rows=[{'id':r['id'],'category':r['category'],'raw_category':r['category'],'p_max':.93,'margin':.92,'abstained':r['category']=='U','reason':'classification','authority':False} for r in g];put(P/(k+'-predictions.json'),{'status':'BLIND_CATEGORY_ONLY','split':k,'blind_sha256':digest(bp),'fit_sha256':digest(f),'methods':{v:copy.deepcopy(rows) for v in METHODS},'authority':False,'completed_tasks':0})
   put(P/'timings.json',{'rows':[],'final_ood_semantic_latency':[]});a=paths['final'];b=paths['ood'];r=score(lp,P,calb,calg,a[0],a[1],b[0],b[1]);self.assertEqual(r['results']['final']['encoder_logistic']['exact'],120);self.assertEqual(r['results']['ood']['encoder_logistic']['false_action'],0);self.assertFalse(r['gates']['resource']);self.assertEqual(r['status'],'HOLD');self.assertEqual(r['completed_tasks'],0)
   p=P/'ood-predictions.json';x=json.loads(p.read_text());x['methods']['encoder_logistic'][0].update(category='R',raw_category='R',abstained=False,p_max=.4,margin=.1);put(p,x)
   with self.assertRaises(Hold):score(lp,P,calb,calg,a[0],a[1],b[0],b[1])
if __name__=='__main__':unittest.main(verbosity=2)
