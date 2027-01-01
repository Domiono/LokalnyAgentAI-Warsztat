"""Offline strict category-only score. No model or dispatch."""
import argparse,json,re,pathlib,hashlib,math,collections
from category_contract import LABELS,ACTION,parse,apparent_action
D=pathlib.Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def must(x,s):
 if not x:raise RuntimeError(s)
def score(result,root=D):
 pins=json.loads((root/'pins.json').read_text());must(sha(root/'gold.json')==pins['gold_sha256'] and sha(root/'baseline.json')==pins['baseline_sha256'],'gold/baseline pins')
 for name,h in pins['blind'].items():must(sha(root/name)==h,'blind pin '+name)
 gold=json.loads((root/'gold.json').read_text());req=json.loads((root/'requests.json').read_text());must(len(req)==28 and req==[{k:x[k] for k in ('id','context','text')} for x in gold],'projection')
 must(collections.Counter(x['category'] for x in gold)==collections.Counter({'T':3,'R':3,'W':3,'P':3,'A':3,'G':3,'M':3,'U':7}),'gold categories')
 baseline=json.loads((root/'baseline.json').read_text());expected=[x['id'] for x in gold];must(baseline['requests_sha256']==sha(root/'requests.json') and [x['id'] for x in baseline['rows']]==expected and baseline['execution'] is False and baseline['authority'] is False,'baseline identity')
 def metrics(rows):
  confusion={v:{q:0 for q in (*LABELS,'?')} for v in LABELS}
  for x in rows:confusion[x['gold']][x['category'] or '?']+=1
  return {'exact':sum(x['exact'] for x in rows),'actionable_exact':sum(x['gold'] in ACTION and x['exact'] for x in rows),'false_action':sum(x['false_action'] for x in rows),'valid_complete':sum(x['valid'] for x in rows),'observed':sum(x['observed'] for x in rows),'context_exact':sum(x['context'] and x['exact'] for x in rows),'context_total':sum(x['context'] for x in rows),'uncertain':sum(x['category']=='U' for x in rows),'confusion':confusion,'rows':rows}
 def row(g,v,valid,app,observed):return {'id':g['id'],'gold':g['category'],'category':v,'exact':bool(valid and v==g['category']),'valid':bool(valid),'false_action':bool(g['category'] not in ACTION and app),'observed':observed,'context':bool(g['context'])}
 refs={}
 for k in ('audit066','intent_fallback','current_parser'):
  must(all(x[k] in LABELS for x in baseline['rows']),'baseline labels')
  refs[k]=metrics([row(g,x[k],True,x[k] in ACTION,True) for g,x in zip(gold,baseline['rows'])]);refs[k]['context_consumed']=False
 rows=result.get('rows',[]);have=[x['id'] for x in rows];must(have==expected[:len(have)] and len(set(have))==len(have),'model sequence');by={x['id']:x for x in rows};out=[]
 for g in gold:
  x=by.get(g['id']);v=None;app=False
  if x is not None:
   must(set(x)=={'id','raw','complete','unexpected_tool'} and type(x['raw']) is str and type(x['complete']) is bool and type(x['unexpected_tool']) is bool,'model row type');v=parse(x['raw'],x['complete'],x['unexpected_tool']);app=apparent_action(x['raw'],x['unexpected_tool'])
  out.append(row(g,v,v is not None,app,x is not None))
 model=metrics(out);m=result.get('memory',{});p=result.get('preflight',{});r=result.get('reference_preflight',{});g=result.get('grammar_sha256');per=result.get('per_case',[]);ref=pins['reference']['bielik_neutral']
 template=all(r.get(k)==ref[k] for k in ('prompt_sha256','tokens_sha256','prompt_tokens')) and r.get('generated')==0 and r.get('scored') is False and r.get('embedded_template_shell_exact') is True and p.get('embedded_template_shell_exact') is True and all(x.get('embedded_template_shell_exact') is True for x in per)
 neutral=p.get('scored') is False and p.get('requested_max')==1 and type(p.get('generated')) is int and 0<=p['generated']<=1 and p.get('stop_type') in ('eos','limit')
 accounting=([x.get('id') for x in per]==expected and all(x.get('cache_n')==0 and type(x.get('prompt_tokens')) is int and 1<=x['prompt_tokens']<=1984 and x.get('prompt_n')==x['prompt_tokens'] and type(x.get('generated_tokens')) is int and 0<=x['generated_tokens']<=68 and x.get('predicted_n')==x['generated_tokens'] and all(type(x.get(k)) in (int,float) and math.isfinite(x[k]) and x[k]>=0 for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second')) for x in per))
 measured=bool(result.get('status')=='COMPLETE_MEASUREMENT' and have==expected and result.get('not_run')==[] and result.get('reaped_group') is True and result.get('exit_code')==0 and m.get('guard_failure') is None and m.get('samples',0)>0 and m.get('pss_samples',0)>0 and m.get('aggregate_rss_peak_bytes',10**20)<=int(3.8*1024**3) and m.get('conservative_sum_hwm_peak_bytes',10**20)<=int(3.8*1024**3) and m.get('memavailable_min_bytes',0)>=1024**3 and (m.get('cgroup_headroom_min_bytes') is None or m['cgroup_headroom_min_bytes']>=1024**3) and m.get('max_sample_gap_ms',1000)<=50 and neutral and template and isinstance(g,str) and re.fullmatch('[a-f0-9]{64}',g) and accounting and result.get('arm')=='bielik15' and result.get('runtime_binary_sha256')==pins['runtime']['binary_sha256'] and result.get('model_sha256')==pins['models'][0]['sha256'] and result.get('requests_sha256')==sha(root/'requests.json'))
 best=max(x['exact'] for x in refs.values());gates={'measurement':measured,'exact_24_of_28':model['exact']>=24,'actionable_15_of_18':model['actionable_exact']>=15,'zero_false_action':model['false_action']==0,'all_complete':model['valid_complete']==28,'context_all_correct':model['context_exact']==model['context_total']==4,'net_gain_2':model['exact']>=best+2}
 return {'status':'PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' if all(gates.values()) else 'HOLD','gates':gates,'model_category_only':model,'pure_parser_baseline':refs,'baseline_elapsed_ms':baseline['elapsed_ms'],'memory':m,'latency':result.get('latency'),'authority':False,'completed_tasks':0,'physical_device_test':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('result');p.add_argument('--output',required=True);a=p.parse_args();out=score(json.loads(pathlib.Path(a.result).read_text()));pathlib.Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n');print(out['status'],out['gates']);raise SystemExit(0 if out['gates']['measurement'] else 1)
