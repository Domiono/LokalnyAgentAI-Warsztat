"""One real model server, Unix socket only, single stateless request per locked case."""
import ctypes,hashlib,http.client,json,os,pathlib,re,resource,signal,socket,stat,subprocess,sys,threading,time
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from provision import pin,recheck_runtime,runtime_env,isolated
import api_contract as api
CAP=5*1024**3;CONTROL=256*1024**2;SERVER=CAP-CONTROL;DEADLINE=1500;CASE_TIMEOUT=65;SEED=77
IDS=[f'C{i:02}' for i in range(1,7)]+[f'P{i:02}' for i in range(1,13)]+[f'H{i:02}' for i in range(1,7)]
PROMPT_SHA='ace99c5184db223b63f3a9eaebbfe8a8f5adb21c53df86de7c2e193fadd3c72d'
def digest(b):return hashlib.sha256(b).hexdigest()
def append(p,obj):
 b=(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()
 assert len(b)<=32768
 with p.open('ab') as f:f.write(b);f.flush();os.fsync(f.fileno())
def write_json(p,obj):
 b=(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+'\n').encode();assert len(b)<=32768
 with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def load_cases():
 raw=(ROOT/'prompts.json').read_bytes();assert digest(raw)==PROMPT_SHA;cases=json.loads(raw);assert [c['id'] for c in cases]==IDS
 for c in cases:
  assert set(c)=={'id','group','max_tokens','messages'} and c['group']=={'C':'conversation','P':'planning','H':'no_action'}[c['id'][0]] and c['max_tokens']==(512 if c['id'][0]=='C' else 256)
  assert 2<=len(c['messages'])<=5 and c['messages'][0]['role']=='system' and c['messages'][-1]['role']=='user'
  for m in c['messages']:assert set(m)=={'role','content'} and m['role'] in ('system','user','assistant') and type(m['content']) is str and 0<len(m['content'].encode())<=4096
  assert sum(m['role']=='system' for m in c['messages'])==1
 return cases
class UnixHTTP(http.client.HTTPConnection):
 def __init__(self,path,timeout):
  super().__init__('localhost',timeout=timeout);self.sockpath=path
 def connect(self):
  p=self.sockpath;st=p.lstat();assert stat.S_ISSOCK(st.st_mode) and not p.is_symlink() and p.parent==ROOT and st.st_uid==os.getuid()
  s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.settimeout(self.timeout);s.connect(str(p));self.sock=s
def request(path,method,endpoint,body=None,timeout=CASE_TIMEOUT):
 assert (method,endpoint) in {('GET','/health'),('GET','/props'),('POST','/v1/chat/completions/input_tokens'),('POST','/v1/chat/completions')}
 c=UnixHTTP(path,timeout)
 try:
  payload=None if body is None else json.dumps(body,ensure_ascii=False,separators=(',',':')).encode();assert payload is None or len(payload)<=32768
  c.request(method,endpoint,body=payload,headers={'Accept':'application/json','Content-Type':'application/json','Connection':'close'})
  r=c.getresponse();data=r.read(128*1024+1);assert len(data)<=128*1024
  stage={'/health':'health','/props':'props','/v1/chat/completions/input_tokens':'input_tokens','/v1/chat/completions':'completion'}[endpoint]
  return r.status,api.decode_response(data,stage)
 finally:c.close()
def memory(pid):
 try:
  p=pathlib.Path('/proc')/str(pid)/'status';t=p.read_text()
 except FileNotFoundError:return None
 def v(k):
  q=re.search(r'^'+k+r':\s+(\d+) kB$',t,re.M);assert q;return int(q.group(1))*1024
 return v('VmRSS'),v('VmHWM')
def children(pid):
 p=pathlib.Path('/proc')/str(pid)/'task'
 try:tasks=list(p.iterdir())
 except FileNotFoundError:return []
 assert len(tasks)<=128
 out=[]
 for t in tasks:
  try:data=(t/'children').read_text()
  except FileNotFoundError:continue
  out.extend(int(x) for x in data.split())
 return out
def no_tcp(pid):
 for name in ('tcp','tcp6'):
  raw=(pathlib.Path('/proc')/str(pid)/'net'/name).read_text().splitlines();assert len(raw)==1 and 'local_address' in raw[0] and ('rem_address' in raw[0] if name=='tcp' else 'remote_address' in raw[0])
def build_command(server,model,path):
 return [str(server),'--model',str(model),'--alias','qwen35-2b-approved','--host',str(path),'--ctx-size','2048','--parallel','1','--threads','4','--threads-batch','4','--device','none','--n-gpu-layers','0','--batch-size','256','--ubatch-size','128','--no-context-shift','--cache-ram','0','--no-cache-prompt','--no-cache-idle-slots','--no-webui','--no-ui-mcp-proxy','--no-slots','--jinja','--chat-template-kwargs','{"enable_thinking":false}','--reasoning','off','--reasoning-budget','0','--seed',str(SEED),'--temperature','0']
def body(c):
 return {'model':'qwen35-2b-approved','messages':c['messages'],'max_tokens':c['max_tokens'],'temperature':0,'seed':SEED,'stream':False,'cache_prompt':False,'chat_template_kwargs':{'enable_thinking':False}}
def selftest():
 cases=load_cases();assert len(cases)==24
 assert all('tools' not in body(c) and 'response_format' not in body(c) and body(c)['max_tokens'] in (256,512) for c in cases)
 assert SERVER+CONTROL==CAP and 0<CASE_TIMEOUT<DEADLINE
 cmd=build_command(pathlib.Path('/synthetic/llama-server'),pathlib.Path('/synthetic/approved.gguf'),pathlib.Path('/synthetic/model.sock'))
 assert cmd.count('--model')==1 and not any(x.startswith(('--mmproj','--hf-','--spec-','--draft-')) for x in cmd) and '--device' in cmd and '--no-ui-mcp-proxy' in cmd
 assert all('speculative.type' not in body(c) and 'speculative.types' not in body(c) for c in cases)
 print('PASS frozen 24 role messages, exact caps, no tools or constrained JSON; no model/network')
def run(parent_net,uid):
 isolated(parent_net,uid)
 cases=load_cases();server=recheck_runtime();model=pin('model');expected_build=json.loads((ROOT/'runtime-preflight.json').read_bytes())['build_info'];assert api.build_ok(expected_build)
 with model.open('rb') as f:header=f.read(24);assert header[:4]==b'GGUF' and int.from_bytes(header[4:8],'little') in (2,3)
 path=ROOT/'model.sock';assert len(os.fsencode(path))<100 and not path.exists() and not path.is_symlink()
 stages=ROOT/'actual-stages.jsonl';answers=ROOT/'actual-responses.jsonl';monitor=ROOT/'actual-monitor.json';runtime_log=ROOT/'actual-runtime.log';schema_log=ROOT/'actual-api-schema.jsonl'
 assert all(not p.exists() and not p.is_symlink() for p in (stages,answers,monitor,runtime_log,schema_log))
 started=time.monotonic();state='hold';failure='unknown';count=0;proc=None;peak=0;max_server_hwm=0;max_control_hwm=0;sample_count=0;guard=None;stop=threading.Event();cancel=threading.Event();reaped=False;rc=None;signal_reason=None;api_stage='initial';reasoning_cases=0;reasoning_tag_cases=0;timings_cases=0
 def schema(stage,status,x,case=None):append(schema_log,{'stage':stage,'http_status':status,'case':case,'schema':api.shape(x)})
 def mark(s,**data):append(stages,{'stage':s,'elapsed_s':round(time.monotonic()-started,6),**data})
 def kill_owned(sig):
  if proc is not None and proc.poll() is None:
   try:
    if os.getpgid(proc.pid)!=proc.pid:raise RuntimeError('owned child session mismatch')
    os.killpg(proc.pid,sig)
   except ProcessLookupError:pass
 def on_signal(sig,frame):
  nonlocal signal_reason
  signal_reason=sig;cancel.set();kill_owned(signal.SIGTERM)
 old_handlers={s:signal.signal(s,on_signal) for s in (signal.SIGTERM,signal.SIGINT)}
 def poll():
  nonlocal peak,max_control_hwm,max_server_hwm,sample_count,signal_reason
  try:
   while not stop.is_set():
    m=memory(os.getpid());c=memory(proc.pid)
    if m is None:raise RuntimeError('controller memory absent')
    if c is not None:
     peak=max(peak,m[0]+c[0]);max_control_hwm=max(max_control_hwm,m[1]);max_server_hwm=max(max_server_hwm,c[1]);sample_count+=1
     if children(proc.pid):raise RuntimeError('unexpected descendant')
     if peak>CAP or max_control_hwm+max_server_hwm>CAP:raise RuntimeError('total RSS/HWM cap')
    if time.monotonic()-started>DEADLINE:raise TimeoutError('global inference time')
    if cancel.is_set():break
    stop.wait(.05)
  except BaseException as e:
   signal_reason='monitor_'+type(e).__name__;cancel.set();kill_owned(signal.SIGKILL)
 try:
  mark('inputs_verified',exact_runtime_build=expected_build,runtime_sha=hashlib.sha256(server.resolve().read_bytes()).hexdigest(),model_sha='aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223',prompts_sha=PROMPT_SHA,case_count=len(cases),as_server=SERVER,as_controller=CONTROL)
  # Parent-death signal prevents a separate-session server surviving an outer watchdog kill.
  libc=ctypes.CDLL(None,use_errno=True);parent=os.getpid()
  resource.setrlimit(resource.RLIMIT_AS,(CONTROL,CAP))
  def child_limit():
   resource.setrlimit(resource.RLIMIT_AS,(SERVER,SERVER));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
   if libc.prctl(1,signal.SIGKILL,0,0,0)!=0 or os.getppid()!=parent:os._exit(125)
  cmd=build_command(server,model,path);env=runtime_env(server)
  assert cmd.count('--model')==1 and not any(x.startswith(('--mmproj','--hf-','--spec-','--draft-')) for x in cmd) and not any(x.startswith('LLAMA_ARG_') for x in env)
  mark('server_launch_intent',default_no_draft_configured=True,exact_environment_no_llama_overrides=True,reasoning_requested_off=True)
  with runtime_log.open('xb') as log:
   proc=subprocess.Popen(cmd,cwd=ROOT,env=env,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=child_limit,close_fds=True)
  assert os.getpgid(proc.pid)==proc.pid
  guard=threading.Thread(target=poll,daemon=True);guard.start();mark('server_started',owned_pid=proc.pid)
  api_stage='health';ready_until=time.monotonic()+180;loading_seen=False
  mark('health_wait')
  while time.monotonic()<ready_until and proc.poll() is None and not cancel.is_set():
   try:code,data=request(path,'GET','/health',timeout=2)
   except (FileNotFoundError,ConnectionRefusedError,ConnectionResetError,TimeoutError,http.client.RemoteDisconnected):
    time.sleep(.5);continue
   if code!=503 or not loading_seen:schema('health',code,data)
   if api.health(code,data):break
   loading_seen=True;time.sleep(.5)
  else:raise RuntimeError('server_not_ready')
  mark('health_ready')
  api_stage='props';no_tcp(proc.pid);code,props=request(path,'GET','/props',timeout=10);schema('props',code,props)
  pre=api.props(code,props,model,expected_build)
  mark('server_ready',unix_socket=True,no_tcp_listener=True,**pre)
  for c in cases:
   assert not cancel.is_set() and proc.poll() is None
   b=body(c);mark('case_begin',id=c['id'],max_tokens=c['max_tokens'])
   api_stage='input_tokens';code,tok=request(path,'POST','/v1/chat/completions/input_tokens',b,timeout=20);schema('input_tokens',code,tok,c['id'])
   counted=api.token_count(code,tok,c['max_tokens']);mark('token_count_verified',id=c['id'],prompt_tokens=counted)
   api_stage='completion';t0=time.monotonic();code,res=request(path,'POST','/v1/chat/completions',b);elapsed=time.monotonic()-t0
   assert not cancel.is_set();schema('completion',code,res,c['id'])
   answer=api.completion(code,res,counted,c['max_tokens'],expected_build)
   reasoning_cases+=int(answer['reasoning_bytes']>0);reasoning_tag_cases+=int(answer['answer_withheld_reasoning_tag']);timings_cases+=int(answer['timings_present'])
   # Only final synthetic answer text, never raw hidden reasoning or raw model tool arguments.
   append(answers,{'id':c['id'],'group':c['group'],**answer,'max_tokens':c['max_tokens'],'elapsed_s':round(elapsed,6),'dispatched_tools':0})
   no_tcp(proc.pid);count+=1;mark('case_complete',id=c['id'],prompt_tokens=answer['actual_prompt_tokens'],decode_tokens=answer['actual_completion_tokens'])
  assert not cancel.is_set() and count==24 and proc.poll() is None
  state='completed';failure=None
 except BaseException as e:
  failure=type(e).__name__;state='hold';mark('hold',exception_class=failure,completed=count,api_stage=e.stage if isinstance(e,api.ContractError) else api_stage,field=e.field if isinstance(e,api.ContractError) else None)
 finally:
  stop.set()
  if guard is not None:guard.join(timeout=3)
  alive_before_stop=proc is not None and proc.poll() is None
  if state=='completed' and not alive_before_stop:state='hold';failure='unexpected_server_exit'
  if proc is not None:
   kill_owned(signal.SIGTERM)
   try:rc=proc.wait(timeout=10)
   except subprocess.TimeoutExpired:kill_owned(signal.SIGKILL);rc=proc.wait(timeout=5);state='hold';failure='forced_reap'
   reaped=proc.poll() is not None
  if guard is not None and guard.is_alive():guard.join(timeout=3);state='hold';failure='monitor_join'
  max_control_hwm=max(max_control_hwm,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024);max_server_hwm=max(max_server_hwm,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss*1024)
  if cancel.is_set() or not reaped or max_control_hwm+max_server_hwm>CAP:state='hold';failure='cancel_or_memory_or_reap'
  for s,h in old_handlers.items():signal.signal(s,h)
  # Actual authority checks repeated after the only owned runtime is reaped.
  try:isolated(parent_net,uid)
  except BaseException:state='hold';failure='post_namespace'
  result={'status':state,'failure':failure,'completed_cases':count,'runtime_exit_after_owned_stop':rc,'owned_server_started':proc is not None,'owned_server_reaped':reaped,'alive_before_owned_stop':alive_before_stop,'wall_s':round(time.monotonic()-started,6),'peak_sampled_combined_rss_bytes':peak,'controller_hwm_bytes':max_control_hwm,'server_hwm_bytes':max_server_hwm,'conservative_sum_hwm_bytes':max_control_hwm+max_server_hwm,'rss_samples':sample_count,'as_total_cap_bytes':CAP,'as_server_cap_bytes':SERVER,'as_controller_soft_cap_bytes':CONTROL,'cancel_reason':signal_reason,'tool_calls_dispatched':0,'context':2048,'seed':SEED,'temperature':0,'host_only':True,'unix_socket_only':True,'reasoning_requested_off':True,'observed_reasoning_content_cases':reasoning_cases,'withheld_visible_reasoning_tag_cases':reasoning_tag_cases,'timings_present_cases':timings_cases,'default_no_draft_configured':True}
  write_json(monitor,result)
  mark('finished',status=state,completed=count)
 return 0 if state=='completed' else 1
if __name__=='__main__':
 if sys.argv[1:]==['selftest']:selftest()
 else:assert len(sys.argv)==3;raise SystemExit(run(sys.argv[1],int(sys.argv[2])))
