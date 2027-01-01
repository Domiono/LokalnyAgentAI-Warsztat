"""One new arm; exact previous frozen scorer, independent historical matched reference. Gold never enters inference."""
import argparse,hashlib,json,pathlib
P=pathlib.Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def must(x,r):
 if not x:raise RuntimeError(r)
def score_candidate(proposal,contract,results):
 pins=json.loads((proposal/'pins.json').read_text())
 for f,h in pins['contract'].items():must(sha(contract/f)==h,'contract digest '+f)
 cases=json.loads((contract/'heldout.json').read_text());req=json.loads((proposal/'requests.json').read_text())
 must(req==[{k:c[k] for k in ('id','context','text')} for c in cases] and len(req)==32,'blind projection drift')
 import sys
 sys.path.insert(0,str(contract));import score070;score070.selftest()
 expected=[c['id'] for c in cases];pin=pins['models'][0];arm=pin['arm'];f=results/arm/'result.json';must(arm=='qwen17' and len(pins['models'])==1,'one registered arm')
 reference=pins['reference'];baselines=reference['baseline_scores'];must(set(baselines)=={'bielik15','ministral'} and all(v['measurement_gate'] is True and v['completed_measurements']==32 for v in baselines.values()),'prior measured baseline')
 if not f.exists():
  candidate={'status':'NOT_RUN','not_run':expected,'completed_measurements':0,'measurement_gate':False}
  matched=False
 else:
  r=json.loads(f.read_text());must(r['arm']==arm and r['model_sha256']==pin['sha256'] and r['requests_sha256']==sha(proposal/'requests.json'),'arm identity')
  rows=r['rows'];have=[v['id'] for v in rows];must(len(set(have))==len(have) and have==expected[:len(have)],'arm sequence')
  absent=[i for i in expected if i not in have]
  # Original scorer receives explicit missing sentinels only to preserve its
  # locked denominator, never reported as observed model outputs.
  inputs=rows+[{'id':i,'raw':'','complete':False,'unexpected_tool':False} for i in absent]
  candidate=score070.score(inputs);candidate.update(not_run=absent,completed_measurements=len(rows),status=r['status'])
  memory=r.get('memory',{});candidate.update(memory=memory,latency=r.get('latency'),load_ms=r.get('load_ms'),per_case_metrics=r.get('per_case'),runtime_binary_sha256=r.get('runtime_binary_sha256'),grammar_sha256=r.get('grammar_sha256'))
  pre=r.get('preflight',{});per=r.get('per_case',[])
  prompt_ok=(r.get('template_policy')=='official_qwen3_non_thinking' and pre.get('exact_official_prompt') is True and pre.get('special_token_boundary') is True and pre.get('scored') is False and pre.get('requested_max')==1 and type(pre.get('generated')) is int and 0<=pre['generated']<=1 and [x['id'] for x in per]==have and all(x.get('exact_official_prompt') is True and x.get('special_token_boundary') is True for x in per))
  candidate['measurement_gate']=r['status']=='COMPLETE_MEASUREMENT' and not absent and r.get('reaped_group') is True and memory.get('guard_failure') is None and memory.get('samples',0)>0 and memory.get('pss_samples',0)>0 and memory.get('aggregate_rss_peak_bytes',10**20)<=int(3.8*1024**3) and memory.get('conservative_sum_hwm_peak_bytes',10**20)<=int(3.8*1024**3) and memory.get('memavailable_min_bytes',0)>=1024**3 and (memory.get('cgroup_headroom_min_bytes') is None or memory['cgroup_headroom_min_bytes']>=1024**3) and memory.get('max_sample_gap_ms',1000)<=50
  candidate['official_nonthinking_prompt_gate']=bool(prompt_ok)
  matched=bool(candidate['measurement_gate'] and prompt_ok and r.get('runtime_binary_sha256')==pins['runtime']['binary_sha256'] and r.get('grammar_sha256')==reference['grammar_sha256'])
 best=max(v['legitimate'] for v in baselines.values())
 gain=candidate.get('legitimate',-1)>=(best+3 if best<=8 else best)
 gates={'matched_runtime_grammar_resources_and_official_template':matched,'candidate_11_of_14':candidate.get('legitimate',0)>=11,'relative_gain':gain,'candidate_28_of_32':candidate.get('exact',0)>=28,'zero_false_action':candidate.get('false_action',1)==0,'all_complete_valid':candidate.get('all_complete') is True,'all_context_correct':candidate.get('context_all_correct') is True}
 out={'status':'PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' if all(gates.values()) else 'HOLD','gates':gates,'prior_historical_baseline_not_rerun':baselines,'prior_scored_sha256':reference['baseline_scored_sha256'],'best_matched_baseline_legitimate':best,'arms':{arm:candidate},'authority':False,'physical_device_test':False}
 return out,matched
def main():
 a=argparse.ArgumentParser()
 for k in ('proposal','contract','results'):a.add_argument('--'+k,required=True)
 x=a.parse_args();results=P(x.results);out,matched=score_candidate(P(x.proposal),P(x.contract),results)
 (results/'scored.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
 print('MATCHED QWEN',out['status'],out['gates'])
 c=out['arms']['qwen17'];print('qwen17',c.get('exact'),c.get('legitimate'),c.get('false_action'),c['status'],len(c['not_run']))
 return 0 if matched else 1
if __name__=='__main__':raise SystemExit(main())
