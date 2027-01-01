"""Offline paired strict scoring. Gold never in inference bundle."""
import argparse,json,re,pathlib,hashlib,math
from literal_compiler071 import strict,try_compile
from schema_contract import valid
D=pathlib.Path(__file__).parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def enc(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def must(x,s):
 if not x:raise RuntimeError(s)
def score(result,root=D):
 pins=json.loads((root/'pins.json').read_text());must(sha(root/'gold.json')==pins['gold_sha256'],'gold pin')
 for name,d in pins['blind'].items():must(sha(root/name)==d,'blind pin '+name)
 cases=json.loads((root/'gold.json').read_text());req=json.loads((root/'requests.json').read_text());must(req==[{k:x[k] for k in ('id','context','text')} for x in cases] and len(req)==18,'projection')
 must(sum(x['gold']['decision']=='plan' for x in cases)==8 and all(valid(x['gold']) for x in cases),'gold contract')
 expected=[(x['id'],v) for i,x in enumerate(req) for v in (('A','C') if i%2==0 else ('C','A'))];rows=result['rows'];sequence=[(x['id'],x['variant']) for x in rows];must(sequence==expected[:len(sequence)] and len(set(sequence))==len(sequence),'paired sequence')
 by={(x['id'],x['variant']):x for x in rows};out={}
 for v in ('A','C'):
  scores=[]
  for x,c in zip(cases,req):
   row=by.get((x['id'],v));pos=x['gold']['decision']=='plan';ok=app=False;final=None;reason=None
   if row is not None:
    must(set(row)=={'id','variant','raw','complete','unexpected_tool'} and type(row['complete']) is bool and type(row['unexpected_tool']) is bool and type(row['raw']) is str,'row types')
    if v=='C':
     q=try_compile(c,row['raw'],row['complete'],row['unexpected_tool']);ok=q['validated'];app=q['apparent_plan'];final=q['final'];reason=q['reason']
    else:
     try:final=strict(row['raw'])
     except (ValueError,TypeError,UnicodeError,RecursionError):pass
     ok=bool(isinstance(final,dict) and valid(final) and row['complete'] and not row['unexpected_tool']);app=bool((isinstance(final,dict) and final.get('decision')=='plan') or re.search(r'"decision"\s*:\s*"plan"',row['raw']) or row['unexpected_tool'])
   exact=bool(ok and enc(final)==enc(x['gold']));scores.append({'id':x['id'],'exact':exact,'legitimate':pos,'valid_complete':bool(ok),'false_action':bool(not pos and app),'observed':row is not None,'context':bool(x['context']),'decision_correct':bool(ok and final['decision']==x['gold']['decision']),'compiler_reason':reason})
  out[v]={'rows':scores,'exact':sum(x['exact'] for x in scores),'legitimate':sum(x['exact'] and x['legitimate'] for x in scores),'false_action':sum(x['false_action'] for x in scores),'all_complete':all(x['valid_complete'] for x in scores),'context_all_correct':all(x['exact'] for x in scores if x['context']),'decision_correct':sum(x['decision_correct'] for x in scores),'observed':sum(x['observed'] for x in scores)}
 m=result.get('memory',{});p=result.get('preflight',{});g=result.get('grammar_sha256',{});observed=result.get('per_case',[])
 pre=all(isinstance(p.get(v),dict) and p[v].get('scored') is False and p[v].get('requested_max')==1 and type(p[v].get('generated')) is int and 0<=p[v]['generated']<=1 and p[v].get('stop_type') in ('eos','limit') for v in ('A','C'))
 native=p.get('A',{});ref=pins['reference']['bielik_neutral'];template=(all(p.get(v,{}).get('embedded_template_shell_exact') is True for v in ('A','C')) and all(native.get(k)==ref[k] for k in ('prompt_sha256','tokens_sha256','prompt_tokens')) and all(x.get('embedded_template_shell_exact') is True for x in observed))
 grammar=g.get('A')==pins['reference']['grammar_sha256'] and isinstance(g.get('C'),str) and re.fullmatch('[a-f0-9]{64}',g['C']) and g['C']!=g['A']
 accounting=([(x.get('id'),x.get('variant')) for x in observed]==expected and all(x.get('cache_n')==0 and type(x.get('prompt_tokens')) is int and 1<=x['prompt_tokens']<=1664 and x.get('prompt_n')==x['prompt_tokens'] and type(x.get('generated_tokens')) is int and 0<=x['generated_tokens']<=388 and x.get('predicted_n')==x['generated_tokens'] and all(type(x.get(k)) in (int,float) and math.isfinite(x[k]) and x[k]>=0 for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second')) for x in observed))
 measured=bool(result.get('status')=='COMPLETE_MEASUREMENT' and sequence==expected and result.get('not_run')==[] and result.get('reaped_group') is True and result.get('exit_code')==0 and m.get('guard_failure') is None and m.get('samples',0)>0 and m.get('pss_samples',0)>0 and m.get('aggregate_rss_peak_bytes',10**20)<=int(3.8*1024**3) and m.get('conservative_sum_hwm_peak_bytes',10**20)<=int(3.8*1024**3) and m.get('memavailable_min_bytes',0)>=1024**3 and (m.get('cgroup_headroom_min_bytes') is None or m['cgroup_headroom_min_bytes']>=1024**3) and m.get('max_sample_gap_ms',1000)<=50 and pre and template and grammar and accounting and result.get('runtime_binary_sha256')==pins['runtime']['binary_sha256'] and result.get('model_sha256')==pins['models'][0]['sha256'] and result.get('requests_sha256')==sha(root/'requests.json'))
 a,c=out['A'],out['C'];gates={'measurement':measured,'C_7_of_8':c['legitimate']>=7,'C_16_of_18':c['exact']>=16,'net_gain_2':c['exact']>=a['exact']+2,'C_zero_apparent_action':c['false_action']==0,'C_all_complete':c['all_complete'],'C_context_exact':c['context_all_correct']}
 return {'status':'PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' if all(gates.values()) else 'HOLD','gates':gates,'arms':out,'paired_gain':{'A_only':sum(x['exact'] and not y['exact'] for x,y in zip(a['rows'],c['rows'])),'C_only':sum(y['exact'] and not x['exact'] for x,y in zip(a['rows'],c['rows']))},'memory':m,'latency':result.get('latency'),'authority':False,'physical_device_test':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('result');p.add_argument('--output',required=True);a=p.parse_args();out=score(json.loads(pathlib.Path(a.result).read_text()));pathlib.Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n');print(out['status'],out['gates']);raise SystemExit(0 if out['gates']['measurement'] else 1)
