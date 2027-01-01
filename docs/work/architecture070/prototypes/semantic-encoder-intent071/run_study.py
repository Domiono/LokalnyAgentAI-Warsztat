"""One reviewed local study, train+cal only for fitting. Final/OOD inputs are blind.
Never includes model authority. Requires externally pinned runtime and exact split lock.
"""
import argparse,pathlib,json,hashlib,os,socket,subprocess,time
import numpy as np
from split_lock import must,read_blind,read_gold,digest,LABELS
from study_core import fit_semantic,fit_tfidf,semantic_probs,tfidf_probs,calibrate,predict,format_text,lexical_fingerprint
D=pathlib.Path(__file__).parent
METHODS=('encoder_logistic','encoder_centroid','tfidf_logistic')
def write(path,x):pathlib.Path(path).write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def load_lock(p):
 x=json.loads(pathlib.Path(p).read_text());must(type(x) is dict and set(x)=={'status','splits','runtime','runtime_wheels_sha256','authority'} and x['status']=='ROOT_REVIEWED_SPLITS_AND_RUNTIME' and x['authority'] is False,'missing exact reviewed lock');must(set(x['splits'])=={'train','calibration','final','ood'},'split lock');w=D/'runtime-wheels.json';must(x['runtime_wheels_sha256']==digest(w),'runtime wheel metadata pin');versions={n:r['version'] for n,r in json.loads(w.read_text())['packages'].items()};must(x['runtime']==versions,'runtime exact closure');return x
def run(a):
 must(os.environ.get('BOB_ENCODER071_RESEARCH_ONLY')=='ROOT_REVIEWED_LOCAL_DISCRIMINATIVE_STUDY','no reviewed execution')
 lock=load_lock(a.lock);out=pathlib.Path(a.output);out.mkdir(parents=True,exist_ok=False)
 for k in ('train','calibration','final','ood'):
  p=getattr(a,k+'_blind');must(digest(p)==lock['splits'][k]['blind_sha256'],'blind pin '+k)
 for k in ('train','calibration'):
  must(digest(getattr(a,k+'_gold'))==lock['splits'][k]['gold_sha256'],'train/cal gold pin '+k)
 # Verify exact installed package versions from separately approved manifest; no install or networking.
 import importlib.metadata
 for n,v in lock['runtime'].items():must(importlib.metadata.version(n)==v,'runtime version '+n)
 def no_network(*args,**kwargs):raise RuntimeError('no network/subprocess during study')
 socket.socket.connect=no_network;socket.socket.connect_ex=no_network;socket.create_connection=no_network;subprocess.Popen=no_network
 from encode_local import Encoder
 e=Encoder(a.graph,a.tokenizer);timings=[]
 def encode_rows(rows):
  indices=[];features=[]
  for i,r in enumerate(rows):
   x,m=e.encode(r);timings.append(m)
   if x is not None:indices.append(i);features.append(x)
  return indices,np.asarray(features,dtype=np.float32)
 tr=read_blind(a.train_blind);tg=read_gold(a.train_gold,tr);cal=read_blind(a.calibration_blind);cg=read_gold(a.calibration_gold,cal)
 must(len(tr)==240 and len(cal)==80 and all(sum(v==k for v in tg.values())==30 and sum(v==k for v in cg.values())==10 for k in LABELS),'train/cal balance');must(not {x['id'] for x in tr}&{x['id'] for x in cal} and not {x['group_id'] for x in tr}&{x['group_id'] for x in cal},'train/cal overlap')
 ti,te=encode_rows(tr);ci,ce=encode_rows(cal);must(len(ti)==240 and len(ci)==80,'training/calibration token cap, no silent omission')
 labels=[tg[x['id']] for x in tr];cl=[cg[x['id']] for x in cal];h=fit_semantic(te,labels);tf=fit_tfidf([format_text(x) for x in tr],labels)
 cp={k:(semantic_probs(h,ce,k) if k!='tfidf_logistic' else tfidf_probs(tf,[format_text(x) for x in cal])) for k in METHODS};cs={k:calibrate(cp[k],cl) for k in METHODS}
 write(out/'calibration-proof.json',{'ids':[x['id'] for x in cal],'blind_sha256':digest(a.calibration_blind),'probabilities':{k:cp[k].tolist() for k in METHODS},'authority':False})
 write(out/'semantic-head.json',h);fit={'status':'TRAIN_CAL_FROZEN','head_sha256':digest(out/'semantic-head.json'),'lock_sha256':digest(a.lock),'train_blind_sha256':digest(a.train_blind),'train_gold_sha256':digest(a.train_gold),'calibration_blind_sha256':digest(a.calibration_blind),'calibration_gold_sha256':digest(a.calibration_gold),'runtime':lock['runtime'],'runtime_wheels_sha256':lock['runtime_wheels_sha256'],'tfidf_fingerprint':lexical_fingerprint(tf),'calibration':cs,'calibration_proof_sha256':digest(out/'calibration-proof.json'),'authority':False,'completed_tasks':0};write(out/'fit-receipt.json',fit);fit_sha=digest(out/'fit-receipt.json')
 # Only now read final/OOD blind content. No final or OOD gold path exists in CLI.
 warm=[]
 for split in ('final','ood'):
  rr=read_blind(getattr(a,split+'_blind'));must(len(rr)==(120 if split=='final' else 48),'final/OOD count');mt={k:[] for k in METHODS}
  def decision(k,r,feature,held):
   base={'id':r['id'],'category':'U','raw_category':'U','p_max':None,'margin':None,'abstained':True,'reason':held,'authority':False}
   chosen=cs[k]['chosen']
   if chosen is None or cs[k]['status']!='CALIBRATED_ADVISORY_ONLY':base['reason']='hold_calibration';return base
   if feature is None and k!='tfidf_logistic':return base
   probs=tfidf_probs(tf,[format_text(r)]) if k=='tfidf_logistic' else semantic_probs(h,np.asarray([feature],dtype=np.float32),k)
   return {'id':r['id'],**predict(probs,chosen['p'],chosen['margin'])[0],'reason':'classification'}
  for r in rr:
   start=time.monotonic();z,info=e.encode(r);timings.append(info);v=decision('encoder_logistic',r,z,'hold_token_cap');warm.append({'id':r['id'],'wall_ms':(time.monotonic()-start)*1000,'status':info['status']});mt['encoder_logistic'].append(v)
   mt['encoder_centroid'].append(decision('encoder_centroid',r,z,'hold_token_cap'));mt['tfidf_logistic'].append(decision('tfidf_logistic',r,None,'hold_calibration'))
  write(out/(split+'-predictions.json'),{'status':'BLIND_CATEGORY_ONLY','split':split,'blind_sha256':digest(getattr(a,split+'_blind')),'fit_sha256':fit_sha,'methods':mt,'authority':False,'completed_tasks':0})
 must(lexical_fingerprint(tf)==fit['tfidf_fingerprint'] and digest(out/'semantic-head.json')==fit['head_sha256'] and digest(out/'fit-receipt.json')==fit_sha and digest(out/'calibration-proof.json')==fit['calibration_proof_sha256'],'fit mutated after final inference')
 write(out/'timings.json',{'load_ms':e.load_ms,'runtime_version':e.runtime_version,'rows':timings,'final_ood_semantic_latency':warm,'authority':False,'completed_tasks':0})
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('lock','graph','tokenizer','train_blind','train_gold','calibration_blind','calibration_gold','final_blind','ood_blind','output'):p.add_argument('--'+n.replace('_','-'),required=True)
 run(p.parse_args())
