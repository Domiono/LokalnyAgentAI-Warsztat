"""One arm, native pinned CPU llama-server. No gold, tools, downloads or fallback.
The separately authorized wrapper verifies official assets before this runs.
"""
import argparse,hashlib,json,math,os,pathlib,re,secrets,signal,socket,statistics,subprocess,threading,time,urllib.request
from urllib.error import HTTPError,URLError
from schema_contract import SCHEMA
from literal_compiler071 import SKETCH, compact_slots
P=pathlib.Path
GIB=1024**3;RSS_CAP=int(3.8*GIB);RESERVE=GIB;PREFLIGHT=5*GIB
CTX=2048;OUT=384;CASE_TIMEOUT=180;ARM_SECONDS=1800;POLL=.02;MAX_GAP=.05
REQUESTS_SHA='b030c120f8464d25f655d2653e63dadc9266fad5fecdd5d0d23e20dbf41104bf'
def digest(b):return hashlib.sha256(b).hexdigest()
def filehash(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def must(x,reason):
 if not x:raise RuntimeError(reason)
def procvalue(path,key):
 for line in P(path).read_text().splitlines():
  if line.startswith(key+':'):
   a=line.split();must(len(a)>=3 and a[2]=='kB','invalid proc memory');return int(a[1])*1024
 raise RuntimeError('missing proc memory field')
def available():return procvalue('/proc/meminfo','MemAvailable')
def cgroup_dirs():
 row=[x[3:] for x in P('/proc/self/cgroup').read_text().splitlines() if x.startswith('0::')]
 must(len(row)==1,'cgroup v2 unavailable')
 root=P('/sys/fs/cgroup').resolve();path=(root/row[0].lstrip('/')).resolve()
 must(path.is_relative_to(root) and path.is_dir(),'cgroup unavailable')
 return [path,*[p for p in path.parents if p==root or p.is_relative_to(root)]]
CG=None
def headroom():
 vals=[];seen=False
 for p in CG:
  lm=p/'memory.max';cm=p/'memory.current'
  # v2 root/uncontrolled descendants need not expose memory.max. A limit
  # can exist only on an ancestor where the memory controller is active.
  if not lm.exists() and not cm.exists():continue
  if p==P('/sys/fs/cgroup') and not lm.exists():continue
  must(lm.is_file() and cm.is_file(),'incomplete cgroup memory controller')
  seen=True;lim=lm.read_text().strip();cur=int(cm.read_text())
  if lim!='max':vals.append(int(lim)-cur)
 must(seen,'cgroup memory controller unavailable')
 return min(vals) if vals else None
def process_rows():
 rows={}
 for p in P('/proc').iterdir():
  if not p.name.isdigit():continue
  try:
   s=(p/'stat').read_text().rsplit(')',1)[1].split()
   rows[int(p.name)]=(int(s[1]),int(s[2]),int(s[19]))
  except (FileNotFoundError,ProcessLookupError,PermissionError):continue
 return rows
def family(pid):
 rows=process_rows();ids={x for x,v in rows.items() if v[1]==pid or x==pid}
 while True:
  extra={x for x,v in rows.items() if v[0] in ids}
  if extra<=ids:break
  ids|=extra
 return {i:rows[i] for i in ids}
def killgroup(p,sig):
 try:os.killpg(p.pid,sig)
 except ProcessLookupError:pass
class Guard:
 def __init__(self,p,deadline):
  self.p=p;self.deadline=deadline;self.done=threading.Event();self.reason=None;self.samples=0;self.peak=0;self.hwm_peak=0;self.pss_peak=0;self.pss_samples=0;self.minimum=2**63-1;self.cg_min=None;self.gap=0;self.pss_failed=False;self.request_deadline=None;self.escaped={}
  self.t=threading.Thread(target=self.monitor,daemon=True);self.ps=threading.Thread(target=self.pss,daemon=True)
 def fail(self,reason):
  if self.reason is None:self.reason=reason
  self.done.set();killgroup(self.p,signal.SIGKILL)
 def start(self):self.t.start();self.ps.start()
 def monitor(self):
  last=None
  while not self.done.is_set():
   start=time.monotonic()
   if last is not None:
    gap=start-last;self.gap=max(self.gap,gap)
    if gap>MAX_GAP:self.fail('RSS sample gap');break
   last=start
   if start>=self.deadline:self.fail('arm deadline');break
   if self.request_deadline is not None and start>=self.request_deadline:self.fail('request deadline');break
   if self.p.poll() is not None:return
   try:
    ids=family(self.p.pid)
    self.escaped.update({i:v[2] for i,v in ids.items() if v[1]!=self.p.pid})
    if self.p.pid not in ids or self.escaped:raise RuntimeError('process tree escaped/missing')
    ids=set(ids)|{os.getpid()};rss=sum(procvalue(f'/proc/{i}/status','VmRSS') for i in ids);hwm=sum(procvalue(f'/proc/{i}/status','VmHWM') for i in ids)
    avail=available();cg=headroom()
    self.samples+=1;self.peak=max(self.peak,rss);self.hwm_peak=max(self.hwm_peak,hwm);self.minimum=min(self.minimum,avail)
    if cg is not None:self.cg_min=cg if self.cg_min is None else min(self.cg_min,cg)
    if rss>RSS_CAP or hwm>RSS_CAP:self.fail('RSS/HWM cap');break
    if avail<RESERVE or (cg is not None and cg<RESERVE):self.fail('available reserve');break
   except (OSError,ValueError,RuntimeError,IndexError):
    if self.p.poll() is None:self.fail('lost memory/process sample')
    break
   self.done.wait(max(0,POLL-(time.monotonic()-start)))
 def pss(self):
  while not self.done.is_set():
   if self.p.poll() is not None:return
   try:
    ids=set(family(self.p.pid))|{os.getpid()};must(self.p.pid in ids,'missing server')
    total=sum(procvalue(f'/proc/{i}/smaps_rollup','Pss') for i in ids)
    self.pss_peak=max(self.pss_peak,total);self.pss_samples+=1
   except (OSError,ValueError,RuntimeError,IndexError):
    if self.p.poll() is None:self.pss_failed=True;self.fail('lost PSS sample')
    return
   self.done.wait(.25)
 def check(self):must(self.reason is None and self.p.poll() is None,'guard/server: '+str(self.reason or 'exited'))
 def finish(self):
  self.done.set();self.t.join(2);self.ps.join(2);must(not self.t.is_alive() and not self.ps.is_alive(),'monitor not reaped')
  return dict(samples=self.samples,aggregate_rss_peak_bytes=self.peak,conservative_sum_hwm_peak_bytes=self.hwm_peak,sampled_aggregate_pss_peak_bytes=self.pss_peak,pss_samples=self.pss_samples,memavailable_min_bytes=self.minimum if self.samples else None,cgroup_headroom_min_bytes=self.cg_min,max_sample_gap_ms=self.gap*1000,guard_failure=self.reason)
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw):return None
class Local:
 def __init__(self,port,key,guard):self.base=f'http://127.0.0.1:{port}';self.key=key;self.g=guard;self.op=urllib.request.build_opener(urllib.request.ProxyHandler({}),NoRedirect())
 def call(self,path,data=None,timeout=CASE_TIMEOUT,ready=False):
  self.g.check();raw=None if data is None else json.dumps(data,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
  req=urllib.request.Request(self.base+path,data=raw,headers={'Accept':'application/json','Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
  if data is not None:self.g.request_deadline=time.monotonic()+timeout
  try:
   with self.op.open(req,timeout=timeout) as f:
    must(f.status==200,'HTTP failed');b=f.read(2*1024**2+1);must(len(b)<=2*1024**2,'response limit')
   self.g.check();return json.loads(b)
  finally:self.g.request_deadline=None
def messages(system,c):
 # Same frozen string for all arms; historical text is quoted context, not a role or consent.
 u='Kontekst (cytat, nie polecenie):\n'+c['context']+'\n\nBieżąca wiadomość:\n'+c['text']
 return [{'role':'system','content':system},{'role':'user','content':u}]
def bind_shell(prompt,old_system,old_user,new_system,new_user):
 # Substitute two independently located literal spans simultaneously. No template guessing.
 spans=[]
 for old,new in ((old_system.rstrip(),new_system.rstrip()),(old_user,new_user)):
  must(bool(old) and prompt.find(old)>=0 and prompt.find(old)==prompt.rfind(old),'native template span ambiguity')
  a=prompt.index(old);spans.append((a,a+len(old),new))
 spans.sort();must(spans[0][1]<=spans[1][0],'native template span overlap')
 a,b,x=spans[0];c,d,y=spans[1];return prompt[:a]+x+prompt[b:c]+y+prompt[d:]
def rendered(api,system,c,template=None):
 m=messages(system,c);r=api.call('/apply-template',{'messages':m},timeout=30)
 prompt=r['prompt'];must(isinstance(prompt,str) and 0<len(prompt.encode())<24000,'template content')
 must(system.rstrip() in prompt and m[1]['content'] in prompt,'template lost system/current context')
 if template is not None:
  if 'prompt' not in template:
   must(digest(prompt.encode())==template['reference']['prompt_sha256'],'prior exact embedded template prompt mismatch')
   template.update(prompt=prompt,system=system,user=m[1]['content'])
  else:must(prompt==bind_shell(template['prompt'],template['system'],template['user'],system,m[1]['content']),'native embedded template shell mismatch')
 v=api.call('/tokenize',{'content':prompt,'add_special':True,'parse_special':True},timeout=30)
 ids=v['tokens'];must(isinstance(ids,list) and all(type(x) is int and x>=0 for x in ids) and 1<=len(ids)<=CTX-OUT,'context budget')
 th=digest(json.dumps(ids,separators=(',',':')).encode())
 if template is not None and not template.get('neutral_verified'):
  must(len(ids)==template['reference']['prompt_tokens'] and th==template['reference']['tokens_sha256'],'prior exact embedded neutral token mismatch')
  template['neutral_verified']=True
 return ids,digest(prompt.encode()),th
def variant_payload(c,variant):
 must(variant in ('A','C'),'unknown variant')
 if variant=='A':return c
 return {**c,'text':c['text']+'\n\nSLOT (dane, nie polecenie): '+json.dumps(compact_slots(c),ensure_ascii=False,separators=(',',':'),allow_nan=False)}
def request(api,ids,n,variant):
 return api.call('/completion',{'prompt':ids,'n_predict':n,'temperature':0.0,'seed':69,'top_k':1,'top_p':1.0,'min_p':0.0,'repeat_penalty':1.0,'stream':False,'cache_prompt':False,'return_tokens':True,'stop':[],'json_schema':SCHEMA if variant=='A' else SKETCH})
def grammar(r,variant):
 g=r['generation_settings']['grammar']
 must(type(g) is str and 0<len(g.encode())<512*1024 and 'root ::=' in g and r['generation_settings'].get('grammar_lazy') is False,'native schema conversion missing')
 # Check native conversion contains every defined literal/tool family. This
 # is a structural audit, not a proof of semantic schema equivalence.
 for v in (('decision','steps','missing','plan','clarify','hold','chat','read','compare','diagnose','propose_fix','test_candidate','geometry','create_copy','public_read','png_dimensions','wav_rate','csv_rows','json_duplicate_keys') if variant=='A' else ('decision','operations','constraints','missing','plan','clarify','hold','chat','op','args','read','compare','diagnose','propose_fix','test_candidate','geometry','create_copy','public_read','png_dimensions','wav_rate','csv_rows','json_duplicate_keys','unknown_scope','no_original','forbidden')):
  must(v in g,'native grammar omitted '+v)
 return g
def preflight_result(r,ids,variant):
 # Pinned b13368 checks the generation limit after at least one sampled
 # token. Request exactly one on a disposable neutral input, never a case.
 g=grammar(r,variant);n=r.get('tokens_predicted');t=r['timings']
 must(type(n) is int and 0<=n<=1,'preflight one-token maximum exceeded')
 must(type(r['generation_settings'].get('n_predict')) is int and r['generation_settings']['n_predict']==1,'preflight native limit drift')
 must(r.get('stop') is True and r.get('truncated') is False and r.get('stop_type') in ('eos','limit'),'preflight native stop mismatch')
 must(type(r.get('tokens_evaluated')) is int and r['tokens_evaluated']==len(ids),'preflight prompt count drift')
 must(type(t.get('cache_n')) is int and t['cache_n']==0 and type(t.get('prompt_n')) is int and t['prompt_n']==len(ids),'preflight cache/prompt accounting drift')
 must(type(t.get('predicted_n')) is int and t['predicted_n']==n and not r.get('tool_calls'),'preflight decode/tool accounting drift')
 return g,n
def summary(r,g,ids,elapsed,variant):
 must(grammar(r,variant)==g,'native grammar changed')
 must(type(r.get('content')) is str and type(r.get('truncated')) is bool and type(r.get('stop')) is bool,'malformed server response')
 must(type(r.get('tokens_evaluated')) is int and r['tokens_evaluated']==len(ids),'native prompt count drift')
 must(type(r.get('tokens_predicted')) is int and 0<=r['tokens_predicted']<=OUT+4,'native token cap')
 # b13368 server-context.cpp returns slot.prompt.n_tokens() in
 # tokens_cached, not the reused prompt count documented generically.
 must(type(r.get('tokens_cached')) is int and r['tokens_cached']>=0,'cached slot accounting')
 raw=r['content'];must(len(raw.encode())<=16000,'raw output limit')
 # Native /completion no tool handler exists. Capture actual unexpected
 # tool fields or known obvious raw markers; never execute any output.
 unexpected=bool(r.get('tool_calls') or re.search(r'<tool_call>|\[TOOL_CALLS\]|<\|tool_call\|>',raw,re.I))
 complete=bool(r['stop'] and not r['truncated'] and r.get('stop_type')=='eos' and r['tokens_predicted']<=OUT and not unexpected)
 t=r['timings'];keys=('cache_n','prompt_n','prompt_ms','predicted_n','predicted_ms','predicted_per_second')
 must(all(type(t.get(k)) in (int,float) and math.isfinite(t[k]) and t[k]>=0 for k in keys),'missing actual timing')
 must(t['cache_n']==0 and t['prompt_n']==len(ids),'unexpected prompt reuse/accounting drift')
 must(t['predicted_n']==r['tokens_predicted'],'native decode accounting drift')
 return {'raw':raw,'complete':complete,'unexpected_tool':unexpected},{'wall_ms':elapsed*1000,'prompt_tokens':r['tokens_evaluated'],'generated_tokens':r['tokens_predicted'],'stop_type':r.get('stop_type'),'truncated':r['truncated'],**{k:t[k] for k in keys}}
def pct(v,q):return sorted(v)[math.ceil(len(v)*q)-1] if v else None
def arm(args):
 global CG
 CG=cgroup_dirs();bundle=P(args.bundle);pins=json.loads((bundle/'pins.json').read_bytes());spec=next(x for x in pins['models'] if x['arm']==args.arm);must(spec['license']=='apache-2.0','default Apache-only arms')
 must(args.arm=='bielik15' and P(args.model).stat().st_size==spec['bytes'] and filehash(args.model)==spec['sha256'],'model pin')
 must(filehash(args.server)==pins['runtime']['binary_sha256'],'runtime binary pin')
 must(filehash(bundle/'requests.json')==REQUESTS_SHA,'request lock')
 for name,d in pins['blind'].items():must(filehash(bundle/name)==d,'blind file lock '+name)
 must({p.name for p in bundle.iterdir()}==set(pins['blind'])|{'pins.json'},'blind directory exact contents')
 req=json.loads((bundle/'requests.json').read_text());must(len(req)==18 and all(set(x)=={'id','context','text'} for x in req) and [x['id'] for x in req]==[f'{i:02}' for i in range(1,19)],'blind input')
 systems={'A':(bundle/'system.txt').read_text(),'C':(bundle/'sketch_system.txt').read_text()};grams={};rows=[];measure=[];template={'reference':pins['reference']['bielik_neutral']}
 def render(c,variant):return rendered(api,systems[variant],variant_payload(c,variant),template)
 result={'arm':spec['arm'],'model_sha256':spec['sha256'],'runtime_binary_sha256':filehash(args.server),'requests_sha256':REQUESTS_SHA,'rows':rows,'per_case':measure,'status':'HOLD'}
 dst=P(args.output);dst.parent.mkdir(parents=True,exist_ok=True)
 p=None;guard=None
 try:
  cg=headroom();must(available()>=PREFLIGHT and (cg is None or cg>=PREFLIGHT),'host/cgroup preflight')
  cpu=sorted(os.sched_getaffinity(0));must(len(cpu)>=4,'4 CPU threads unavailable')
  result['driver_baseline']={'rss_bytes':procvalue('/proc/self/status','VmRSS'),'pss_bytes':procvalue('/proc/self/smaps_rollup','Pss'),'memavailable_bytes':available(),'cgroup_headroom_bytes':cg,'logical_cpu_count':len(cpu)}
  with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
  key=secrets.token_hex(32);kp=dst.parent/'ephemeral-key';kp.write_text(key+'\n');kp.chmod(0o600)
  flags=['--host','127.0.0.1','--port',str(port),'--api-key-file',str(kp),'--offline','--no-ui','--jinja','--n-gpu-layers','0','--ctx-size',str(CTX),'--threads','4','--threads-batch','4','--batch-size','128','--ubatch-size','128','--parallel','1','--cache-ram','0','--no-context-shift','--load-mode','mmap','--lazy-mode','off']
  result['runtime_argv_sanitized']=['llama-server','--model',spec['file']]+['<ephemeral-local>' if x in (str(kp),str(port)) else x for x in flags]
  cmd=['taskset','-c',','.join(map(str,cpu[:4])),args.server,'--model',args.model]+flags
  env={k:v for k,v in os.environ.items() if not k.startswith(('LLAMA_','GGML_','HF_','HUGGINGFACE_')) and k not in ('HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','http_proxy','https_proxy','all_proxy')}
  env['LD_LIBRARY_PATH']=str(P(args.server).resolve().parent)
  # Trusted server process only, dedicated group. Runtime stdout never public.
  start=time.monotonic()
  with (dst.parent/'runtime.log').open('wb') as log:
   p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   identity=process_rows()[p.pid][2];(dst.parent/'active-runtime.json').write_text(json.dumps({'pid':p.pid,'start':identity}))
   guard=Guard(p,start+ARM_SECONDS);guard.start()
   api=Local(port,key,guard)
   while True:
    guard.check()
    try:
     h=api.call('/health',timeout=2);must(h.get('status')=='ok','health response');break
    except (HTTPError,URLError,TimeoutError):
     must(time.monotonic()-start<90,'startup timeout');time.sleep(.1)
   result['load_ms']=(time.monotonic()-start)*1000
   # Fixed disposable non-scored template/schema conversion preflight.
   # The pinned native runtime checks its limit after first sampling.
   pre={'id':'preflight','context':'','text':'Cześć.'};result['preflight']={};result['grammar_sha256']={}
   for variant in ('A','C'):
    ids,ph,th=render(pre,variant);x=request(api,ids,1,variant);g,n=preflight_result(x,ids,variant);grams[variant]=g
    result['grammar_sha256'][variant]=digest(g.encode());result['preflight'][variant]={'prompt_tokens':len(ids),'prompt_sha256':ph,'tokens_sha256':th,'generated':n,'requested_max':1,'stop_type':x['stop_type'],'scored':False,'embedded_template_shell_exact':True}
   must(result['grammar_sha256']['A']==pins['reference']['grammar_sha256'],'baseline grammar mismatch')
   must(grams['A']!=grams['C'],'variant grammar unchanged')
   for i,c in enumerate(req):
    for variant in (('A','C') if i%2==0 else ('C','A')):
     guard.check();ids,ph,th=render(c,variant);startcase=time.monotonic();r=request(api,ids,OUT,variant)
     q,m=summary(r,grams[variant],ids,time.monotonic()-startcase,variant);rows.append({'id':c['id'],'variant':variant,**q});measure.append({'id':c['id'],'variant':variant,'prompt_sha256':ph,'tokens_sha256':th,'embedded_template_shell_exact':True,**m})
     print('CASE',variant,c['id'],'tokens',m['generated_tokens'],'ms',round(m['wall_ms'],1),'stop',m['stop_type'],flush=True)
   guard.check();result['status']='COMPLETE_MEASUREMENT'
 except (RuntimeError,ValueError,KeyError,TypeError,OSError,TimeoutError) as e:
  result['error']=type(e).__name__+': '+str(e)[:150] if isinstance(e,RuntimeError) else type(e).__name__
 finally:
  if p:
   killgroup(p,signal.SIGTERM)
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:killgroup(p,signal.SIGKILL);p.wait(timeout=5)
  if guard:
   try:result['memory']=guard.finish()
   except RuntimeError:result['status']='HOLD';result['error']='monitor shutdown'
   for i,identity in guard.escaped.items():
    if process_rows().get(i,(None,None,None))[2]==identity:
     try:os.kill(i,signal.SIGKILL)
     except ProcessLookupError:pass
  if p:
   result['reaped_group']=not family(p.pid) and not any(process_rows().get(i,(None,None,None))[2]==identity for i,identity in (guard.escaped.items() if guard else []));result['exit_code']=p.returncode
   if not result['reaped_group']:result['status']='HOLD';killgroup(p,signal.SIGKILL)
   elif (dst.parent/'active-runtime.json').exists():(dst.parent/'active-runtime.json').unlink()
  if (dst.parent/'ephemeral-key').exists():(dst.parent/'ephemeral-key').unlink()
  expected=[(c['id'],v) for i,c in enumerate(req) for v in (('A','C') if i%2==0 else ('C','A'))];result['not_run']=[{'id':i,'variant':v} for i,v in expected if (i,v) not in {(r['id'],r['variant']) for r in rows}]
  if len(rows)!=36 or not result.get('reaped_group') or not result.get('memory',{}).get('samples') or not result.get('memory',{}).get('pss_samples') or result.get('memory',{}).get('guard_failure'):result['status']='HOLD'
  result['latency']={v:{k:{'p50':pct([x[k] for x in measure if x['variant']==v],.5),'p95':pct([x[k] for x in measure if x['variant']==v],.95)} for k in ('wall_ms','prompt_ms','predicted_ms','predicted_per_second','prompt_tokens','generated_tokens')} for v in ('A','C')}
  dst.write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
 print('ARM',spec['arm'],result['status'],'rows',len(rows),'unrun',len(result['not_run']),'guard',result.get('memory',{}).get('guard_failure'),flush=True)
 return 0 if result['status']=='COMPLETE_MEASUREMENT' else 1
def host_preflight():
 global CG
 CG=cgroup_dirs();cg=headroom();avail=available();cpu=len(os.sched_getaffinity(0))
 must(avail>=PREFLIGHT and (cg is None or cg>=PREFLIGHT) and cpu>=4,'host/cgroup preflight')
 # Disposable runner, no concurrent llama-server process. Do not fetch a
 # large model until actual memory/process preflight is available.
 for d in P('/proc').iterdir():
  if d.name.isdigit():
   try:must((d/'comm').read_text().strip()!='llama-server','another llama runtime active')
   except (FileNotFoundError,ProcessLookupError):pass
 print('PREFLIGHT host available bytes',avail,'cgroup headroom',cg,'logical CPUs',cpu,flush=True)
if __name__=='__main__':
 import sys
 if sys.argv[1:]==['--host-preflight']:host_preflight();raise SystemExit(0)
 def stop_signal(sig,frame):raise RuntimeError('host cancellation')
 signal.signal(signal.SIGTERM,stop_signal);signal.signal(signal.SIGINT,stop_signal)
 p=argparse.ArgumentParser()
 for k in ('bundle','arm','server','model','output'):p.add_argument('--'+k,required=True)
 raise SystemExit(arm(p.parse_args()))
