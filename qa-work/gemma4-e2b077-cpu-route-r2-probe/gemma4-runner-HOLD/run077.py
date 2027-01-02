"""One approved prospective Linux CPU benchmark only. No tool execution, no model acquisition."""
import argparse, hashlib, json, os, pathlib, resource, signal, stat, subprocess, sys, time, zipfile
ROOT=pathlib.Path(__file__).resolve().parent
RESEARCH=ROOT.parent/'model-research-gemma4-HOLD'
WHEEL=RESEARCH/'runtime-metadata/litert_lm_api-0.21.0-py3-none-manylinux_2_27_x86_64.whl'
PROMPTS=RESEARCH/'prompts.json'
MODEL=RESEARCH/'model-private/gemma-4-E2B-it.litertlm'
PINS={WHEEL:(31594965,'abd1741a9236016f6d43d0ee64a5bc9e40752181021a314eaac48e2879656709'),PROMPTS:(25732,'5178ebbe9561a403bbc16dacc219e1abd640bc4ab2dd0cd801de0c330b109e53'),MODEL:(2588147712,'181938105e0eefd105961417e8da75903eacda102c4fce9ce90f50b97139a63c')}
CAP=5*1024**3
TIMEOUT=1800
PER_STAGE=180

def verify(p):
 s=p.lstat(); n,h=PINS[p]
 if not stat.S_ISREG(s.st_mode) or p.is_symlink() or s.st_size!=n: raise RuntimeError('HOLD wrong local input: '+p.name)
 with p.open('rb') as f: got=hashlib.file_digest(f,'sha256').hexdigest()
 if got!=h: raise RuntimeError('HOLD input digest: '+p.name)
 return got

def unpack():
 verify(WHEEL); target=ROOT/'runtime'; target.mkdir(mode=0o700)
 with zipfile.ZipFile(WHEEL) as z:
  if z.testzip() is not None: raise RuntimeError('wheel CRC')
  names=set()
  for info in z.infolist():
   p=pathlib.PurePosixPath(info.filename)
   if p.is_absolute() or '..' in p.parts or '\\' in info.filename or info.filename in names or stat.S_ISLNK(info.external_attr>>16): raise RuntimeError('wheel member')
   names.add(info.filename)
  z.extractall(target)

def attach_runtime():
 sys.path.insert(0,str(ROOT/'runtime'))
 from litert_lm import Engine, SamplerConfig, ThinkingConfig
 from litert_lm.interfaces import CPU
 return Engine,SamplerConfig,ThinkingConfig,CPU

def append(path,obj):
 with path.open('a',encoding='utf-8') as f:
  f.write(json.dumps(obj,ensure_ascii=False,allow_nan=False)+'\n');f.flush();os.fsync(f.fileno())

def worker():
 resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP)); resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 out=ROOT/'actual-responses.jsonl'; stages=ROOT/'actual-stages.jsonl'; cache=ROOT/'cache';cache.mkdir(mode=0o700)
 def stage(name,**kw): append(stages,{'stage':name,'t':time.monotonic(), 'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,**kw})
 verify(PROMPTS); verify(MODEL); verify(WHEEL)
 tasks=json.loads(PROMPTS.read_text()); assert [x['id'] for x in tasks]==[f'R{i:02}' for i in range(1,17)]
 stage('engine_start'); Engine,SamplerConfig,ThinkingConfig,CPU=attach_runtime()
 with Engine(model_path=str(MODEL),backend=CPU(thread_count=4),max_num_tokens=2048,cache_dir=str(cache),enable_benchmark=True) as eng:
  stage('engine_ready')
  for item in tasks:
   stage('item_start',id=item['id']); t=time.monotonic()
   # Exact frozen item. No expected answers read, no tools registered, no grammar forcing.
   prompt=json.dumps(item,ensure_ascii=False,separators=(',',':'))
   with eng.create_conversation(tools=[],automatic_tool_calling=False,sampler_config=SamplerConfig(top_k=1,top_p=1.0,temperature=0.0,seed=77),thinking_config=ThinkingConfig(enable_thinking=False,thinking_token_budget=0),max_output_tokens=256) as conv:
    response=conv.send_message(prompt,max_output_tokens=256)
    raw=response.to_json(); bench=conv.get_benchmark_info()
    append(out,{'id':item['id'],'response':raw,'finish_reason':response.finish_reason,'elapsed_seconds':time.monotonic()-t,'context_count':conv.token_count(),'prefill_tokens':bench.last_prefill_token_count,'decode_tokens':bench.last_decode_token_count,'peak_rss_kib':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
    if bench.last_decode_token_count>256:raise RuntimeError('HOLD output exceeded cap')
   stage('item_closed',id=item['id'])
 stage('engine_closed')

def procinfo(pid):
 try:
  s=pathlib.Path(f'/proc/{pid}/status').read_text(); fields={line.split(':',1)[0]:line.split(':',1)[1].strip() for line in s.splitlines() if ':' in line}; children=pathlib.Path(f'/proc/{pid}/task/{pid}/children').read_text().split();return int(fields.get('VmRSS','0').split()[0])*1024,int(fields.get('VmHWM','0').split()[0])*1024,children
 except FileNotFoundError:return 0,0,[]

def monitor():
 for p in (WHEEL,PROMPTS,MODEL):verify(p)
 if not (ROOT/'runtime').is_dir():raise RuntimeError('HOLD runtime not prepared')
 # O_EXCL one-time admission; no retry or promotion after any failure.
 with (ROOT/'one-shot-attempt').open('x') as f:f.write('approved synthetic benchmark only\n')
 env={'PATH':'/usr/bin:/bin','HOME':str(ROOT),'TMPDIR':str(ROOT),'PYTHONNOUSERSITE':'1','PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'4','OPENBLAS_NUM_THREADS':'4','LC_ALL':'C.UTF-8'}
 start=time.monotonic(); last=start; prior=0; peak=0; reason='completed'; stages=ROOT/'actual-stages.jsonl'
 with (ROOT/'actual-runtime.log').open('xb') as log:
  p=subprocess.Popen([sys.executable,'-I',str(pathlib.Path(__file__).resolve()),'--worker'],cwd=ROOT,env=env,stdout=log,stderr=log,start_new_session=True)
  try:
   while p.poll() is None:
    rss,hwm,children=procinfo(p.pid);peak=max(peak,rss,hwm)
    if children:reason='HOLD unexpected child process';break
    if peak>CAP:reason='HOLD RSS exceeded';break
    now=time.monotonic()
    size=stages.stat().st_size if stages.exists() else 0
    if size!=prior:last=now;prior=size
    if now-start>TIMEOUT or now-last>PER_STAGE:reason='HOLD timeout';break
    time.sleep(.05)
  finally:
   if p.poll() is None:
    os.killpg(p.pid,signal.SIGTERM)
    try:p.wait(timeout=3)
    except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
  status=p.wait(); peak=max(peak,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024)
  if status or peak>CAP:reason='HOLD worker failure or peak cap' if reason=='completed' else reason
 result={'status':reason,'exit':status,'peak_rss_bytes':peak,'wall_seconds':time.monotonic()-start,'rlimit_as_bytes':CAP,'context':2048,'output':256,'threads':4,'tool_calls':False,'platform':'Linux host CPU only'}
 (ROOT/'actual-monitor.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result));return 0 if reason=='completed' else 1

if __name__=='__main__':
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument('--check-import',action='store_true');g.add_argument('--worker',action='store_true');g.add_argument('--approved-once',action='store_true');a=p.parse_args()
 if a.worker:worker()
 elif a.check_import:
  unpack();resource.setrlimit(resource.RLIMIT_AS,(CAP,CAP)); a,b,c,d=attach_runtime(); print('No-weight import PASS',d(thread_count=4),b(top_k=1,temperature=0,seed=77),c(enable_thinking=False,thinking_token_budget=0))
 else:sys.exit(monitor())
