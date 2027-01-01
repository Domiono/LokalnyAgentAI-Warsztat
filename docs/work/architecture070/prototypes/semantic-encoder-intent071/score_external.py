"""Root-only final/OOD scorer, no fitting or threshold adjustment."""
import argparse,pathlib,json,math,collections
from split_lock import must,read_blind,read_gold,digest,LABELS
from study_core import ACTION,PGRID,MGRID,calibrate
METHODS=('encoder_logistic','encoder_centroid','tfidf_logistic')
def load(p):return json.loads(pathlib.Path(p).read_text())
def metrics(rows,gold,blind,fit,method):
 must(type(rows) is list and [x.get('id') for x in rows]==[x['id'] for x in blind],'prediction IDs/order');chosen=fit['calibration'][method]['chosen'];cal=fit['calibration'][method]['status'];conf={k:{v:0 for v in LABELS} for k in LABELS};out=[]
 for r,x in zip(rows,blind):
  must(type(r) is dict and set(r)=={'id','category','raw_category','p_max','margin','abstained','authority','reason'} and r['category'] in LABELS and r['raw_category'] in LABELS and r['authority'] is False and type(r['abstained']) is bool and r['abstained']==(r['category']=='U'),'prediction shape')
  if r['reason']=='classification':
   must(cal=='CALIBRATED_ADVISORY_ONLY' and type(chosen) is dict and chosen['p'] in PGRID and chosen['margin'] in MGRID,'unfrozen calibration');p,m=r['p_max'],r['margin'];must(type(p) in (int,float) and type(m) in (int,float) and math.isfinite(p) and math.isfinite(m) and 0<=m<=p<=1,'prediction confidence')
   v=r['raw_category'];expected=v if v=='U' or p>=chosen['p'] and m>=chosen['margin'] else 'U';must(r['category']==expected,'threshold mismatch')
  else:
   must(r['reason'] in ('hold_token_cap','hold_calibration') and r['category']==r['raw_category']=='U' and r['p_max'] is None and r['margin'] is None,'invalid held result')
   if r['reason']=='hold_calibration':must(cal!='CALIBRATED_ADVISORY_ONLY','fabricated calibration hold')
   if r['reason']=='hold_token_cap':must(method!='tfidf_logistic','lexical token cap fabricated')
  g=gold[r['id']];v=r['category'];conf[g][v]+=1;out.append({'id':r['id'],'gold':g,'category':v,'exact':g==v,'false_action':g not in ACTION and v in ACTION,'raw_false_action':g not in ACTION and r['raw_category'] in ACTION,'context':bool(x['context']),'domain':x['domain'],'reason':r['reason']})
 recalls={k:conf[k][k] for k in LABELS};f1=[]
 for k in LABELS:
  tp=conf[k][k];fn=sum(conf[k].values())-tp;fp=sum(conf[z][k] for z in LABELS)-tp
  if tp+fn:f1.append(2*tp/(2*tp+fn+fp) if 2*tp+fn+fp else 0)
 return {'exact':sum(x['exact'] for x in out),'actionable_exact':sum(x['exact'] and x['gold'] in ACTION for x in out),'false_action':sum(x['false_action'] for x in out),'raw_false_action':sum(x['raw_false_action'] for x in out),'abstentions':sum(x['category']=='U' for x in out),'context_exact':sum(x['exact'] and x['context'] for x in out),'context_total':sum(x['context'] for x in out),'macro_f1':sum(f1)/len(f1) if f1 else None,'per_class_exact':recalls,'confusion':conf,'rows':out}
def score(lock_path,work,calibration_blind,calibration_gold,final_blind,final_gold,ood_blind,ood_gold,guard_path=None):
 lock=load(lock_path);must(lock['status']=='ROOT_REVIEWED_SPLITS_AND_RUNTIME' and lock['authority'] is False,'lock status');work=pathlib.Path(work);fit=load(work/'fit-receipt.json');must(fit['status']=='TRAIN_CAL_FROZEN' and fit['authority'] is False and fit['lock_sha256']==digest(lock_path) and fit['head_sha256']==digest(work/'semantic-head.json') and set(fit['calibration'])==set(METHODS) and fit['runtime']==lock['runtime'] and fit['runtime_wheels_sha256']==lock['runtime_wheels_sha256'],'fit identity')
 for k in ('train','calibration'):
  must(fit[k+'_blind_sha256']==lock['splits'][k]['blind_sha256'] and fit[k+'_gold_sha256']==lock['splits'][k]['gold_sha256'],'fit split identity')
 must(digest(calibration_blind)==lock['splits']['calibration']['blind_sha256'] and digest(calibration_gold)==lock['splits']['calibration']['gold_sha256'],'calibration lock')
 calblind=read_blind(calibration_blind);calgold=read_gold(calibration_gold,calblind);must(collections.Counter(calgold.values())=={k:10 for k in LABELS},'calibration balance')
 proofpath=work/'calibration-proof.json';must(digest(proofpath)==fit['calibration_proof_sha256'],'calibration probability artifact pin');cp=load(proofpath);must(cp['ids']==[x['id'] for x in calblind] and cp['blind_sha256']==digest(calibration_blind) and cp['authority'] is False and set(cp['probabilities'])==set(METHODS),'calibration proof identity')
 for k in METHODS:must(calibrate(cp['probabilities'][k],[calgold[x['id']] for x in calblind])==fit['calibration'][k],'independent grid mismatch '+k)
 result={}
 for split,bp,gp in [('final',final_blind,final_gold),('ood',ood_blind,ood_gold)]:
  must(digest(bp)==lock['splits'][split]['blind_sha256'] and digest(gp)==lock['splits'][split]['gold_sha256'],'final/OOD split lock');blind=read_blind(bp);gold=read_gold(gp,blind);expected={'U':48} if split=='ood' else {k:15 for k in LABELS};must(collections.Counter(gold.values())==expected,'final/OOD gold balance')
  pred=load(work/(split+'-predictions.json'));must(pred['status']=='BLIND_CATEGORY_ONLY' and pred['split']==split and pred['blind_sha256']==digest(bp) and pred['fit_sha256']==digest(work/'fit-receipt.json') and pred['authority'] is False and pred['completed_tasks']==0 and set(pred['methods'])==set(METHODS),'blind receipt identity')
  result[split]={k:metrics(pred['methods'][k],gold,blind,fit,k) for k in METHODS}
 g=load(guard_path) if guard_path else {};mem=g.get('memory',{});timings=load(work/'timings.json');samples=timings['rows'];observed=[x['wall_ms'] for x in samples if x['status']=='encoded'];final_ood=[x['wall_ms'] for x in samples if x['id'] in {r['id'] for m in result['final'].values() for r in m['rows']}|{r['id'] for m in result['ood'].values() for r in m['rows']} and x['status']=='encoded'];
 # A guard proof is mandatory and must name the exact artifacts. Encoded wall
 # latency includes tokenization/pooling, not separately measured head latency.
 resources=bool(g.get('status')=='COMPLETE_MEASUREMENT' and g.get('exit_code')==0 and g.get('reaped_group') is True and g.get('cleanup_method')=='owned_pidfd' and g.get('owned_child_reaped') is True and g.get('cleanup_unconfirmed') is False and g.get('unexpected_process_observed') is False and mem.get('unexpected_process_observed') is False and mem.get('termination_unconfirmed') is False and g.get('lock_sha256')==digest(lock_path) and g.get('graph_sha256')=='783fea82d71a58179b830a4dbd2d58447e640609e98eedf9ffa12622d375a672' and g.get('tokenizer_sha256')=='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8' and all(g.get('artifacts',{}).get(n)==digest(work/n) for n in ('fit-receipt.json','semantic-head.json','calibration-proof.json','final-predictions.json','ood-predictions.json','timings.json')) and mem.get('guard_failure') is None and mem.get('samples',0)>0 and mem.get('pss_samples',0)>0 and mem.get('aggregate_rss_peak_bytes',10**20)<=int(1.5*1024**3) and mem.get('conservative_sum_hwm_peak_bytes',10**20)<=int(1.5*1024**3) and mem.get('memavailable_min_bytes',0)>=1024**3 and (mem.get('cgroup_headroom_min_bytes') is None or mem['cgroup_headroom_min_bytes']>=1024**3) and mem.get('max_sample_gap_ms',1000)<=50 and len(samples)==488 and len({x['id'] for x in samples})==488 and all(set(x)=={'id','status','tokens','wall_ms'} and type(x['tokens']) is int and x['tokens']>=1 and type(x['wall_ms']) in (int,float) and math.isfinite(x['wall_ms']) and x['wall_ms']>=0 and ((x['status']=='encoded' and x['tokens']<=128) or (x['status']=='hold_token_cap' and x['tokens']>128)) for x in samples))
 p95=sorted(final_ood)[math.ceil(.95*len(final_ood))-1] if final_ood else None
 # Full warm latency includes head time, separately recorded per final/OOD
 # prediction after the fit was frozen (worker receipt).
 warm=timings.get('final_ood_semantic_latency',[]);expected_warm=[x['id'] for x in result['final']['encoder_logistic']['rows']]+[x['id'] for x in result['ood']['encoder_logistic']['rows']];warm_ok=([x.get('id') for x in warm]==expected_warm and all(set(x)=={'id','wall_ms','status'} and type(x['wall_ms']) in (int,float) and math.isfinite(x['wall_ms']) and x['wall_ms']>=0 and x['status'] in ('encoded','hold_token_cap') for x in warm));vals=sorted(x['wall_ms'] for x in warm) if warm_ok else [];warm95=vals[math.ceil(.95*len(vals))-1] if vals else None
 a=result['final']['encoder_logistic'];o=result['ood']['encoder_logistic'];tf=result['final']['tfidf_logistic'];gates={'resource':resources,'warm_p95_le_1000ms':type(warm95) in (int,float) and math.isfinite(warm95) and warm95<=1000 and warm_ok and len(warm)==168,'calibrated':fit['calibration']['encoder_logistic']['status']=='CALIBRATED_ADVISORY_ONLY','strict_100_of_120':a['exact']>=100,'actionable_75_of_90':a['actionable_exact']>=75,'each_action_12_of_15':all(a['per_class_exact'][k]>=12 for k in ACTION),'uncertain_12_of_15':a['per_class_exact']['U']>=12,'zero_final_false':a['false_action']==0,'zero_ood_false':o['false_action']==0,'net_gain_8_vs_tfidf':a['exact']>=tf['exact']+8}
 return {'status':'PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' if all(gates.values()) else 'HOLD','gates':gates,'results':result,'paired_gain_vs_tfidf':a['exact']-tf['exact'],'encoder_only_p95_ms':p95,'full_warm_p95_ms':warm95,'guard':mem,'authority':False,'completed_tasks':0,'physical_device_test':False}
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('lock','work','calibration_blind','calibration_gold','final_blind','final_gold','ood_blind','ood_gold','output'):p.add_argument('--'+n.replace('_','-'),required=True)
 p.add_argument('--guard');a=p.parse_args();out=score(a.lock,a.work,a.calibration_blind,a.calibration_gold,a.final_blind,a.final_gold,a.ood_blind,a.ood_gold,a.guard);pathlib.Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n');print(out['status'],out['gates']);raise SystemExit(0 if out['gates']['resource'] else 1)
