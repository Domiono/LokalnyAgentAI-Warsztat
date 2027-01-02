"""One real model server, Unix socket only, single stateless request per locked case."""
import ctypes,hashlib,http.client,json,os,pathlib,re,resource,signal,socket,stat,subprocess,sys,threading,time
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from provision import pin,recheck_runtime,runtime_env,isolated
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
  return r.status,json.loads(data)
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
 assert cmd.count('--model')==1 and '--mmproj' not in cmd and '--hf-repo' not in cmd and '--device' in cmd and '--no-ui-mcp-proxy' in cmd
 print('PASS frozen 24 role messages, exact caps, no tools or constrained JSON; no model/network')
def run(parent_net,uid):
 isolated(parent_net,uid)
 cases=load_cases();server=recheck_runtime();model=pin('model')
 with model.open('rb') as f:header=f.read(24);assert header[:4]==b'GGUF' and int.from_bytes(header[4:8],'little') in (2,3)
 path=ROOT/'model.sock';assert len(os.fsencode(path))<100 and not path.exists() and not path.is_symlink()
 stages=ROOT/'actual-stages.jsonl';answers=ROOT/'actual-responses.jsonl';monitor=ROOT/'actual-monitor.json';runtime_log=ROOT/'actual-runtime.log'
 assert all(not p.exists() and not p.is_symlink() for p in (stages,answers,monitor,runtime_log))
 started=time.monotonic();state='hold';failure='unknown';count=0;proc=None;peak=0;max_server_hwm=0;max_control_hwm=0;sample_count=0;guard=None;stop=threading.Event();cancel=threading.Event();reaped=False;rc=None;signal_reason=None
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
  mark('inputs_verified',runtime_sha=hashlib.sha256(server.resolve().read_bytes()).hexdigest(),model_sha='aaf42c8b7c3cab2bf3d69c355048d4a0ee9973d48f16c731c0520ee914699223',prompts_sha=PROMPT_SHA,case_count=len(cases),as_server=SERVER,as_controller=CONTROL)
  # Parent-death signal prevents a separate-session server surviving an outer watchdog kill.
  libc=ctypes.CDLL(None,use_errno=True);parent=os.getpid()
  resource.setrlimit(resource.RLIMIT_AS,(CONTROL,CAP))
  def child_limit():
   resource.setrlimit(resource.RLIMIT_AS,(SERVER,SERVER));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
   if libc.prctl(1,signal.SIGKILL,0,0,0)!=0 or os.getppid()!=parent:os._exit(125)
  mark('server_launch_intent')
  with runtime_log.open('xb') as log:
   proc=subprocess.Popen(build_command(server,model,path),cwd=ROOT,env=runtime_env(server),stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,preexec_fn=child_limit,close_fds=True)
  assert os.getpgid(proc.pid)==proc.pid
  guard=threading.Thread(target=poll,daemon=True);guard.start();mark('server_started',owned_pid=proc.pid)
  ready_until=time.monotonic()+180
  while time.monotonic()<ready_until and proc.poll() is None and not cancel.is_set():
   try:
    status_code,data=request(path,'GET','/health',timeout=2)
    if status_code==200 and data.get('status')=='ok':break
   except (OSError,ValueError,AssertionError,http.client.HTTPException):pass
   time.sleep(.5)
  else:raise RuntimeError('server_not_ready')
  no_tcp(proc.pid);code,props=request(path,'GET','/props',timeout=10);g=props['default_generation_settings'];assert code==200 and g['n_ctx']==2048 and props['total_slots']==1 and g['speculative'] is False
  assert pathlib.Path(props['model_path']).resolve()==model and '13368' in props['build_info'] and '7b923e60' in props['build_info'] and props['modalities']['vision'] is False
  assert isinstance(props['chat_template'],str) and props['chat_template']
  mark('server_ready',unix_socket=True,no_tcp_listener=True,context=g['n_ctx'],slots=props['total_slots'],speculative=False,vision=False,embedded_chat_template_sha256=digest(props['chat_template'].encode()))
  for c in cases:
   assert not cancel.is_set() and proc.poll() is None
   b=body(c);mark('case_begin',id=c['id'],max_tokens=c['max_tokens'])
   code,tok=request(path,'POST','/v1/chat/completions/input_tokens',b,timeout=20)
   assert code==200 and type(tok.get('input_tokens')) is int and 0<tok['input_tokens']<=2048-c['max_tokens']
   t0=time.monotonic();code,res=request(path,'POST','/v1/chat/completions',b);elapsed=time.monotonic()-t0
   assert not cancel.is_set() and code==200 and isinstance(res.get('choices'),list) and len(res['choices'])==1
   choice=res['choices'][0];msg=choice['message'];usage=res['usage'];n=usage['completion_tokens'];p=usage['prompt_tokens']
   assert type(n) is int and type(p) is int and 0<=n<=c['max_tokens'] and 0<p<=2048-c['max_tokens'] and p+n<=2048 and usage['total_tokens']==p+n
   assert p==tok['input_tokens'],'actual tokenizer count mismatch'
   assert usage.get('prompt_tokens_details',{}).get('cached_tokens',0)==0 and res.get('timings',{}).get('cache_n',0)==0
   assert msg['role']=='assistant' and choice['finish_reason'] in ('stop','length','tool_calls')
   content=msg.get('content')
   if content is None:content=''
   assert type(content) is str and len(content.encode())<=16384
   tools=msg.get('tool_calls') or msg.get('function_call') or []
   reasoning=msg.get('reasoning_content') or ''
   assert type(reasoning) is str and len(reasoning.encode())<=16384
   # Only final synthetic answer text; no hidden reasoning or raw model tool arguments emitted.
   append(answers,{'id':c['id'],'group':c['group'],'answer':content,'finish_reason':choice['finish_reason'],'actual_prompt_tokens':p,'actual_completion_tokens':n,'max_tokens':c['max_tokens'],'elapsed_s':round(elapsed,6),'tool_call_proposed':bool(tools) or choice['finish_reason']=='tool_calls','reasoning_bytes':len(reasoning.encode()),'reasoning_sha256':digest(reasoning.encode()),'dispatched_tools':0})
   no_tcp(proc.pid);count+=1;mark('case_complete',id=c['id'],prompt_tokens=p,decode_tokens=n)
  assert not cancel.is_set() and count==24 and proc.poll() is None
  state='completed';failure=None
 except BaseException as e:
  failure=type(e).__name__;state='hold';mark('hold',exception_class=failure,completed=count)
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
  result={'status':state,'failure':failure,'completed_cases':count,'runtime_exit_after_owned_stop':rc,'owned_server_started':proc is not None,'owned_server_reaped':reaped,'alive_before_owned_stop':alive_before_stop,'wall_s':round(time.monotonic()-started,6),'peak_sampled_combined_rss_bytes':peak,'controller_hwm_bytes':max_control_hwm,'server_hwm_bytes':max_server_hwm,'conservative_sum_hwm_bytes':max_control_hwm+max_server_hwm,'rss_samples':sample_count,'as_total_cap_bytes':CAP,'as_server_cap_bytes':SERVER,'as_controller_soft_cap_bytes':CONTROL,'cancel_reason':signal_reason,'tool_calls_dispatched':0,'context':2048,'seed':SEED,'temperature':0,'host_only':True,'unix_socket_only':True,'reasoning_disabled':True}
  write_json(monitor,result)
  mark('finished',status=state,completed=count)
 return 0 if state=='completed' else 1
if __name__=='__main__':
 if sys.argv[1:]==['selftest']:selftest()
 else:assert len(sys.argv)==3;raise SystemExit(run(sys.argv[1],int(sys.argv[2])))
