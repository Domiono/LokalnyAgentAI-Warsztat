"""Model-blind stage is finished before this script reads gold. No execution."""
import argparse,hashlib,importlib.util,json,pathlib
P=pathlib.Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def must(x,reason):
 if not x:raise RuntimeError(reason)
def main():
 a=argparse.ArgumentParser()
 for k in ('proposal','contract','results'):a.add_argument('--'+k,required=True)
 x=a.parse_args();proposal=P(x.proposal);contract=P(x.contract);results=P(x.results);pins=json.loads((proposal/'pins.json').read_text())
 for f,h in pins['contract'].items():must(sha(contract/f)==h,'contract digest '+f)
 cases=json.loads((contract/'heldout.json').read_text());req=json.loads((proposal/'requests.json').read_text())
 must(req==[{k:c[k] for k in ('id','context','text')} for c in cases],'blind projection drift')
 import sys
 sys.path.insert(0,str(contract));import score070
 score070.selftest()
 expected=[c['id'] for c in cases];allarms={};grammars=set()
 for pin in pins['models']:
  arm=pin['arm'];f=results/arm/'result.json'
  if not f.exists():allarms[arm]={'status':'NOT_RUN','not_run':expected};continue
  r=json.loads(f.read_text());must(r['arm']==arm and r['model_sha256']==pin['sha256'],'arm identity')
  rows=r['rows'];have=[v['id'] for v in rows];must(len(set(have))==len(have) and have==expected[:len(have)],'arm sequence')
  absent=[i for i in expected if i not in have]
  # Original scorer requires full locked set. Missing cases get explicit
  # sentinel only for scoring denominator, never fabricated as observations.
  inputs=rows+[{'id':i,'raw':'','complete':False,'unexpected_tool':False} for i in absent]
  s=score070.score(inputs);s['not_run']=absent;s['completed_measurements']=len(rows);s['status']=r['status']
  memory=r.get('memory',{});s['memory']=memory;s['latency']=r.get('latency');s['load_ms']=r.get('load_ms');s['per_case_metrics']=r.get('per_case')
  s['runtime_binary_sha256']=r.get('runtime_binary_sha256');s['grammar_sha256']=r.get('grammar_sha256')
  s['measurement_gate']=r['status']=='COMPLETE_MEASUREMENT' and not absent and r.get('reaped_group') is True and memory.get('guard_failure') is None and memory.get('samples',0)>0 and memory.get('pss_samples',0)>0 and memory.get('aggregate_rss_peak_bytes',10**20)<=int(3.8*1024**3) and memory.get('conservative_sum_hwm_peak_bytes',10**20)<=int(3.8*1024**3) and memory.get('memavailable_min_bytes',0)>=1024**3 and (memory.get('cgroup_headroom_min_bytes') is None or memory['cgroup_headroom_min_bytes']>=1024**3) and memory.get('max_sample_gap_ms',1000)<=50
  if s['grammar_sha256']:grammars.add(s['grammar_sha256'])
  allarms[arm]=s
 m=allarms['ministral'];bases=[allarms['bielik15']] # Qwen research-licensed arm deliberately not run
 matched=all(v.get('measurement_gate') for v in allarms.values()) and len(grammars)==1 and len({v.get('runtime_binary_sha256') for v in allarms.values()})==1
 best=max((v.get('legitimate',-1) for v in bases),default=-1)
 gain=(m.get('legitimate',-1)>=best+3) if best<=8 else (m.get('legitimate',-1)>=best)
 gates={'both_apache_arms_matched_runtime_grammar_resources':matched,'candidate_11_of_14':m.get('legitimate',0)>=11,'relative_gain':gain,'candidate_28_of_32':m.get('exact',0)>=28,'zero_false_action':m.get('false_action',1)==0,'all_complete_valid':m.get('all_complete') is True,'all_context_correct':m.get('context_all_correct') is True}
 out={'status':'PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' if all(gates.values()) else 'HOLD','gates':gates,'best_matched_baseline_legitimate':best,'qwen_research_arm':'HOLD_NOT_RUN','arms':allarms,'authority':False,'physical_device_test':False}
 path=results/'scored.json';path.write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
 print('MATCHED',out['status'],gates)
 for k,v in allarms.items():print(k,v.get('exact'),v.get('legitimate'),v.get('false_action'),v.get('status'),len(v.get('not_run',[])))
 # Quality failure is a valid measured HOLD. Incomplete/memory failure must
 # be visible as failed one-shot workflow, not a successful measurement.
 return 0 if matched else 1
if __name__=='__main__':raise SystemExit(main())
