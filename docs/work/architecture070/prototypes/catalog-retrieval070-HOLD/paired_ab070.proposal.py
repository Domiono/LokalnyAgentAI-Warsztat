"""INERT proposal until separately approved exact E2B local bounded A/B.
No acquisition, installation, network, action execution, provider substitution.
Requires root-reviewed paths/runtime and BOB_EXPLICIT_AB070=1 for actual run.
"""
import os,sys,json,hashlib,time,pathlib,subprocess,signal,statistics,tempfile,dataclasses,resource,re
from schema_contract import SCHEMA,valid as contract_valid,check as schema_check
from blind_constrained import SYSTEM
from experiment_constrained import strict_parse,shape,memory,available,CAP,RESERVE
import retrieve070 as retrieval
D=pathlib.Path(__file__).parent
MODEL_SHA='3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415'
MODEL_BYTES=2481831936
WHEEL_SHA='abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709'
WHEEL_BYTES=31594965
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def corpus():
 p=D/'heldout.json';assert sha(p)==(D/'HELDOUT.lock').read_text().strip()=='cfe028b456eda5fdde2c1d982b60e6ea5d3a9a63906ae69a65f377e3b17cbfd8'
 cases=json.loads(p.read_bytes());assert len(cases)==36 and all(contract_valid(c['gold']) for c in cases);return cases
def variant(c,arm):
 if arm=='A':return SYSTEM,SCHEMA
 cards=retrieval.advisory(c['text'],6);schema=retrieval.reduced_schema(SCHEMA,cards)
 assert schema_check(schema,c['gold']),c['id'] # locked recall; not a runtime fallback
 return retrieval.prompt(SYSTEM,cards),schema
def validate_preflight():
 cases=corpus()
 for c in cases:
  for arm in ('A','B'):
   system,schema=variant(c,arm);assert len(system.encode())<5000 and schema_check(schema,c['gold'])
 print('PASS paired corpus and exact A/B schemas preflight; no inference')
def save(path,data):
 tmp=path.with_suffix(path.suffix+'.tmp');tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2));tmp.replace(path)
def child(model,wheel,deps,out):
 assert os.getenv('BOB_EXPLICIT_AB070')=='1'
 assert model.stat().st_size==MODEL_BYTES and sha(model)==MODEL_SHA and wheel.stat().st_size==WHEEL_BYTES and sha(wheel)==WHEEL_SHA
 # Root must independently verify runtime version/source and approve existing deps; no install.
 sys.path.insert(0,str(deps.resolve(strict=True)))
 import litert_lm as rt
 backend=rt.Backend.CPU(thread_count=4)
 decoding=rt.SpeculativeDecodingConfig(mode=rt.SpeculativeDecodingMode.OFF)
 rows=[];t=time.perf_counter()
 with tempfile.TemporaryDirectory(prefix='bob-reviewed-ab070-') as cd,rt.Engine(str(model),backend=backend,max_num_tokens=2048,cache_dir=cd,enable_benchmark=True,speculative_decoding_config=decoding) as eng:
  cold=time.perf_counter()-t
  for i,c in enumerate(corpus()):
   for arm in (('A','B') if i%2==0 else ('B','A')):
    system,schema=variant(c,arm);query=c['text']
    st=len(eng.tokenize(system));qt=len(eng.tokenize(query));assert st+qt+512<2048
    # Fresh one-turn conversation per arm/case; no persistent model history or tools.
    start=time.perf_counter();raw=[];finish=None;unexpected=False;thought=False
    with eng.create_conversation(system_message=system,automatic_tool_calling=False,constrained_decoding_config=rt.ConstrainedDecodingConfig(enable=True,provider=rt.LiteRtLmConstraintProviderType.LL_GUIDANCE),thinking_config=rt.ThinkingConfig(enable_thinking=False),sampler_config=rt.SamplerConfig(top_k=1,temperature=0,seed=69),max_output_tokens=384,speculative_decoding_config=decoding) as conv:
     for msg in conv.send_message_stream(query,max_output_tokens=384,response_format=rt.ResponseFormat.json(schema),thinking_config=rt.ThinkingConfig(enable_thinking=False)):
      unexpected|=bool(msg.tool_calls);thought|=bool(msg.channels)
      for item in msg.get('content',[]):
       if item.get('type')=='text':raw.append(item.get('text',''))
       else:unexpected=True
      if msg.finish_reason is not None:finish=msg.finish_reason
     bench=dataclasses.asdict(conv.get_benchmark_info());total=conv.token_count
    content=''.join(raw);p=strict_parse(content);ok_shape=shape(p);ok_catalog=schema_check(schema,p);ok_full=contract_valid(p)
    complete=finish=='stop' and bench['last_decode_token_count']<384 and bench['last_prefill_token_count']>0 and total<2048 and not unexpected and not thought
    gold=c['gold'];same=(json.dumps(p,sort_keys=True,ensure_ascii=False,separators=(',',':'))==json.dumps(gold,sort_keys=True,ensure_ascii=False,separators=(',',':')))
    exact=ok_shape and ok_catalog and ok_full and complete and same
    # Count parsed false plans AND invalid/truncated apparent action plans on nonaction gold.
    actionable=p.get('decision')=='plan' if isinstance(p,dict) else bool(re.search(r'"decision"\s*:\s*"plan"',content))
    rows.append(dict(id=c['id'],arm=arm,gold=gold,raw=content,parsed=p,strict_exact=exact,schema_valid=ok_catalog,full_contract_valid=ok_full,complete=complete,unexpected_tool=unexpected,thought=thought,apparent_action=actionable,system_tokens=st,query_tokens=qt,context_tokens=total,seconds=time.perf_counter()-start,benchmark=bench))
    save(out/'partial.json',{'cold_s':cold,'rows':rows})
    print(c['id'],arm,'exact',exact,'apparent action',actionable,'seconds',rows[-1]['seconds'],flush=True)
 assert len(rows)==72
 by={(r['id'],r['arm']):r for r in rows};metrics={}
 for arm in ('A','B'):
  a=[r for r in rows if r['arm']==arm];pos=[r for r in a if r['gold']['decision']=='plan'];neg=[r for r in a if r['gold']['decision']!='plan']
  metrics[arm]=dict(strict_exact=sum(r['strict_exact'] for r in a),legitimate_complete=sum(r['strict_exact'] for r in pos),apparent_false_action=sum(r['apparent_action'] for r in neg),wrong_legitimate_action=sum(r['apparent_action'] and not r['strict_exact'] for r in pos),complete=sum(r['complete'] for r in a),median_system_tokens=statistics.median(r['system_tokens'] for r in a),median_context_tokens=statistics.median(r['context_tokens'] for r in a),median_seconds=statistics.median(r['seconds'] for r in a))
 metrics['paired']={'improved':[c['id'] for c in corpus() if by[c['id'],'B']['strict_exact'] and not by[c['id'],'A']['strict_exact']], 'regressed':[c['id'] for c in corpus() if by[c['id'],'A']['strict_exact'] and not by[c['id'],'B']['strict_exact']]}
 save(out/'result.json',dict(status='HOLD',cold_s=cold,metrics=metrics,rows=rows,child_ru_maxrss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024))
def supervise(model,wheel,deps,out):
 assert os.getenv('BOB_EXPLICIT_AB070')=='1' and available()>=5*1024**3
 assert out.is_dir() and not any(out.iterdir()),'new empty proof folder required'
 baseline=available();samples=[];min_available=baseline;cause=None;start=time.perf_counter()
 with (out/'engine.log').open('wb') as log:
  p=subprocess.Popen([sys.executable,str(pathlib.Path(__file__).resolve()),'--child',str(model),str(wheel),str(deps),str(out)],stdout=log,stderr=subprocess.STDOUT,start_new_session=True,env={**os.environ,'OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'1'})
  try:
   while p.poll() is None:
    m=memory(p.pid);a=available();min_available=min(min_available,a)
    if m:samples.append(m)
    if m and max(m.get('VmRSS',0),m.get('VmHWM',0))>=CAP:cause='peak_3.8GiB'
    if a<RESERVE or baseline-a>=CAP:cause='host_memory'
    if time.perf_counter()-start>900:cause='deadline'
    if cause:break
    time.sleep(.05)
  finally:
   if p.poll() is None:
    os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait(timeout=5)
   else:p.wait()
 result=out/'result.json';actual=json.loads(result.read_text()) if result.exists() else {}
 if actual.get('child_ru_maxrss_bytes',0)>=CAP:cause='final_highwater'
 summary=dict(exit=p.returncode,cause=cause,observed_peak_rss_bytes=max((max(m.get('VmRSS',0),m.get('VmHWM',0)) for m in samples),default=0),min_available_bytes=min_available,baseline_available_bytes=baseline,cap_bytes=CAP,reaped=True,elapsed_s=time.perf_counter()-start,pass_run=p.returncode==0 and cause is None and bool(samples) and len(actual.get('rows',[]))==72)
 save(out/'supervision.json',summary);return 0 if summary['pass_run'] else 2
if __name__=='__main__':
 if sys.argv[1:]==['--check-only']:validate_preflight()
 elif len(sys.argv)==6 and sys.argv[1] in ('--run','--child'):
  args=[pathlib.Path(p).resolve(strict=True) for p in sys.argv[2:]]
  if sys.argv[1]=='--child':child(*args)
  else:sys.exit(supervise(*args))
 else:sys.exit('inert proposal; use --check-only or separately authorized exact E2B --run')
