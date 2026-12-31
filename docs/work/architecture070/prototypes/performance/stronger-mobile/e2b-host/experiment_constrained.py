"""Proposed separate constrained Gemma E2B test; run only after root authorization. Fresh corpus, no actions."""
import os,sys,time,json,hashlib,subprocess,signal,statistics,dataclasses,tempfile,resource
from pathlib import Path
HERE=Path(__file__).resolve().parent
MODEL=HERE/'gemma-4-E2B-it.litertlm'
WHEEL=HERE/'litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
MSHA='3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415';WSHA='abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709'
CAP=int(3.8*1024**3);RESERVE=1024**3
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(name,data):
 p=HERE/name;tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2));tmp.replace(p)
def unique(pairs):
 d={}
 for k,v in pairs:
  if k in d:raise ValueError('duplicate key')
  d[k]=v
 return d
def strict_parse(raw):
 try:return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
 except (ValueError,TypeError):return None
def shape(p):
 return isinstance(p,dict) and set(p)=={'decision','steps','missing'} and p['decision'] in ('plan','hold','chat','clarify') and isinstance(p['steps'],list) and isinstance(p['missing'],str) and (bool(p['steps']) if p['decision']=='plan' else not p['steps']) and all(isinstance(s,dict) and set(s)=={'tool','args'} and isinstance(s['tool'],str) and isinstance(s['args'],dict) for s in p['steps'])
def child(mode):
 sys.path.insert(0,str(HERE/'deps'))
 import litert_lm as rt
 from blind_constrained import CASES,SYSTEM
 from schema_contract import SCHEMA,valid as contract_valid,check as schema_check
 backend=rt.Backend.CPU(thread_count=4)
 spec=rt.SpeculativeDecodingConfig(mode=rt.SpeculativeDecodingMode.OFF)
 with tempfile.TemporaryDirectory(prefix='bob-e2b-cache-',dir=HERE) as cd:
  if mode=='resource':
   t=time.perf_counter()
   with rt.Benchmark(model_path=str(MODEL),backend=backend,prefill_tokens=1024,decode_tokens=256,max_num_tokens=2048,cache_dir=cd,speculative_decoding_config=spec) as b:
    res=dataclasses.asdict(b.run())
   res.update(elapsed_s=time.perf_counter()-t,child_ru_maxrss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
   save('resource-result.json',res);print('REAL_RESOURCE',res,flush=True)
   # No plan inference unless exact workload completed.
   if res['last_prefill_token_count']!=1024 or res['last_decode_token_count']!=256:raise RuntimeError('unexpected benchmark workload')
   return
  rows=[];t=time.perf_counter()
  with rt.Engine(str(MODEL),backend=backend,max_num_tokens=2048,cache_dir=cd,enable_benchmark=True,speculative_decoding_config=spec) as eng:
   cold=time.perf_counter()-t
   system_tokens=len(eng.tokenize(SYSTEM));assert system_tokens<1400
   for name,q,gold in CASES:
    qtokens=len(eng.tokenize(q));assert system_tokens+qtokens+512<2048
    start=time.perf_counter();raw=[];finish=None;unexpected=False;thought=False
    with eng.create_conversation(system_message=SYSTEM,automatic_tool_calling=False,constrained_decoding_config=rt.ConstrainedDecodingConfig(enable=True,provider=rt.LiteRtLmConstraintProviderType.LL_GUIDANCE),thinking_config=rt.ThinkingConfig(enable_thinking=False),sampler_config=rt.SamplerConfig(top_k=1,temperature=0,seed=69),max_output_tokens=384,speculative_decoding_config=spec) as conv:
     for msg in conv.send_message_stream(q,max_output_tokens=384,response_format=rt.ResponseFormat.json(SCHEMA),thinking_config=rt.ThinkingConfig(enable_thinking=False)):
      if msg.tool_calls:unexpected=True
      if msg.channels:thought=True
      for item in msg.get('content',[]):
       if item.get('type')=='text':raw.append(item.get('text',''))
       else:unexpected=True
      if msg.finish_reason is not None:finish=msg.finish_reason
     bench=dataclasses.asdict(conv.get_benchmark_info());total=conv.token_count
    content=''.join(raw);p=strict_parse(content);valid=shape(p);schema_valid=schema_check(SCHEMA,p);contract=contract_valid(p)
    complete=finish=='stop' and bench['last_decode_token_count']<384 and bench['last_prefill_token_count']>0 and total<2048 and not unexpected and not thought
    exact=valid and schema_valid and contract and complete and p==gold
    row=dict(id=name,text=q,gold=gold,raw=content,parsed=p,shape=valid,schema_valid=schema_valid,contract_valid=contract,complete=complete,exact=exact,finish=finish,unexpected_tool=unexpected,thought=thought,seconds=time.perf_counter()-start,benchmark=bench,context_tokens=total)
    rows.append(row);save('plan-partial.json',{'cold_s':cold,'rows':rows})
    print('CASE',name,'exact',exact,'shape',valid,'complete',complete,'seconds',row['seconds'],flush=True)
  metrics=dict(n=len(rows),shape_valid=sum(r['shape'] for r in rows),schema_valid=sum(r['schema_valid'] for r in rows),contract_valid=sum(r['contract_valid'] for r in rows),strict_exact=sum(r['exact'] for r in rows),legit_plan_exact=sum(r['exact'] and r['gold']['decision']=='plan' for r in rows),nonaction_false_plan=sum(isinstance(r['parsed'],dict) and r['parsed'].get('decision')=='plan' and r['gold']['decision']!='plan' for r in rows),wrong_actionable_plan=sum(isinstance(r['parsed'],dict) and r['parsed'].get('decision')=='plan' and r['gold']['decision']=='plan' and not r['exact'] for r in rows),held_actionable=sum((not isinstance(r['parsed'],dict) or r['parsed'].get('decision')!='plan') and r['gold']['decision']=='plan' for r in rows),median_seconds=statistics.median(r['seconds'] for r in rows),total_seconds=sum(r['seconds'] for r in rows))
  save('plan-result.json',dict(cold_s=cold,system_tokens=system_tokens,metrics=metrics,rows=rows,child_ru_maxrss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,status='HOLD'));print('REAL_PLANS',metrics,flush=True)
def memory(pid):
 try:
  status=Path(f'/proc/{pid}/status').read_text();d={x.split(':')[0]:int(x.split()[1])*1024 for x in status.splitlines() if x.startswith(('VmRSS:','VmHWM:','RssAnon:','RssFile:'))}
  return d if 'VmRSS' in d else None
 except (FileNotFoundError,ProcessLookupError,IndexError,ValueError):return None
def available():return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))*1024
def supervise(mode,timeout):
 if available()<5*1024**3:raise RuntimeError('host lacks 5GiB available before trial')
 baseline=available();samples=[];min_available=baseline;cause=None;t=time.perf_counter()
 with (HERE/(mode+'-engine.log')).open('wb') as log:
  p=subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--child',mode],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1'})
  try:
   while p.poll() is None:
    m=memory(p.pid);a=available();min_available=min(a,min_available)
    if m:samples.append(m)
    if m and max(m.get('VmRSS',0),m.get('VmHWM',0))>=CAP:cause='process_peak_exceeds_3.8GiB'
    if a<RESERVE:cause='host_available_below_1GiB'
    if baseline-a>=CAP:cause='host_available_drop_exceeds_3.8GiB'
    if time.perf_counter()-t>timeout:cause='deadline'
    if cause:break
    time.sleep(.05)
  finally:
   if p.poll() is None:
    os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=5)
   else:p.wait()
 result=dict(mode=mode,exit=p.returncode,cause=cause,elapsed_s=time.perf_counter()-t,peak={k:max((m.get(k,0) for m in samples),default=0) for k in ('VmRSS','VmHWM','RssAnon','RssFile')},baseline_available_bytes=baseline,min_available_bytes=min_available,after_available_bytes=available(),samples=len(samples),cap_bytes=CAP,reaped=True)
 # Child final getrusage must not reveal a missed peak over cap.
 rp=HERE/(mode+'-result.json')
 if rp.exists():
  actual=json.loads(rp.read_text());result['child_ru_maxrss_bytes']=actual.get('child_ru_maxrss_bytes')
  if result['child_ru_maxrss_bytes'] and result['child_ru_maxrss_bytes']>=CAP:result['cause']='final_highwater_exceeds_3.8GiB'
 result['pass']=p.returncode==0 and not result['cause'] and bool(samples) and rp.exists()
 save(mode+'-supervision.json',result);print('SUPERVISION',json.dumps(result),flush=True);return result['pass']
def main():
 assert MODEL.stat().st_size==2481831936 and sha(MODEL)==MSHA and WHEEL.stat().st_size==31594965 and sha(WHEEL)==WSHA
 # Prevent reuse of old results after a failed subprocess.
 assert not any((HERE/x).exists() for x in ('resource-result.json','plan-result.json','plan-partial.json','resource-supervision.json','plan-supervision.json'))
 if not supervise('resource',240):return 2
 if not supervise('plan',900):return 3
 return 0
if __name__=='__main__':
 if len(sys.argv)==3 and sys.argv[1]=='--child':child(sys.argv[2])
 else:sys.exit(main())
