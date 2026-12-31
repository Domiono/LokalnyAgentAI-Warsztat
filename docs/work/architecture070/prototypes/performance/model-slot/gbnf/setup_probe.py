"""One separate fresh direct GBNF diagnostic. Run only on exclusive authorized lease.
Official b13368 /apply-template -> /tokenize -> /completion, observed model template.
No user data or execution. Grammar syntax != semantic authority.
"""
import os,sys,json,time,subprocess,secrets,socket,http.client,threading,statistics,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parent))
import benchmark_slots as b,blind_slots as catalog
from fresh_gbnf import CASES
TEMPLATE="{{bos_token}}{% for message in messages %}{{'<|im_start|>' + message['role'] + '\n' + message['content'] + '<|im_end|>' + '\n'}}{% endfor %}{% if add_generation_prompt %}{{ '<|im_start|>assistant\n' }}{% endif %}"
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run():
 assert sha(b.MODEL)==b.MODEL_SHA and b.MODEL.stat().st_size==b.MODEL_SIZE and sha(b.HERE/'runtime.tar.gz')==b.RUNTIME_SHA
 meta=json.loads((HERE.parent/'template-metadata.json').read_text())
 assert meta['tokenizer.chat_template']==TEMPLATE and meta['tokenizer.ggml.bos_token_id']==1 and meta['tokenizer.ggml.eos_token_id']==4
 grammar=(HERE/'slots.gbnf').read_text()
 with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 key=secrets.token_urlsafe(24)
 cmd=[str(b.ENGINE),'-m',str(b.MODEL),'--host','127.0.0.1','--port',str(port),'-c','3072','-t','4','--parallel','1','--jinja','--no-ui','--api-key',key,'--cache-ram','0','--reasoning','off']
 with (HERE/'setup-probe-engine.log').open('wb') as log:
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'LD_LIBRARY_PATH':str(b.ENGINE.parent)})
  samples=[];done=threading.Event()
  def sample():
   while not done.is_set():
    r=b.memory(p.pid)
    if r:samples.append(r)
    done.wait(.1)
  thread=threading.Thread(target=sample,daemon=True);thread.start()
  def call(path,payload=None,timeout=90):
   conn=http.client.HTTPConnection('127.0.0.1',port,timeout=timeout)
   try:
    conn.request('GET' if payload is None else 'POST',path,body=json.dumps(payload,ensure_ascii=False).encode() if payload is not None else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    r=conn.getresponse();data=r.read()
    if r.status!=200:raise RuntimeError('HTTP '+str(r.status)+' '+data.decode(errors='replace')[:500])
    return json.loads(data)
   finally:conn.close()
  result={'model_sha':b.MODEL_SHA,'runtime_sha':b.RUNTIME_SHA,'grammar_sha':sha(HERE/'slots.gbnf'),'rows':[],'error':None}
  try:
   t=time.perf_counter()
   for _ in range(160):
    if p.poll() is not None:raise RuntimeError('engine exited')
    try:call('/health',timeout=.5);break
    except (OSError,RuntimeError):time.sleep(.25)
   else:raise RuntimeError('cold start timeout')
   result['cold_s']=time.perf_counter()-t;result['initial']=b.memory(p.pid)
   props=call('/props')
   label,q,expected=CASES[0]
   messages=[{'role':'system','content':catalog.SYSTEM},{'role':'user','content':q}]
   prompt=call('/apply-template',{'messages':messages})['prompt']
   expected_template='<s>'+''.join('<|im_start|>'+m['role']+'\n'+m['content']+'<|im_end|>\n' for m in messages)+'<|im_start|>assistant\n'
   tokens=call('/tokenize',{'content':prompt,'add_special':False,'parse_special':True})['tokens']
   result['preflight']={'props_template':props.get('chat_template'),'same_template':props.get('chat_template')==TEMPLATE,'actual_prompt':prompt,'expected_prompt':expected_template,'same_prompt':prompt==expected_template,'token_count':len(tokens),'first_12':tokens[:12],'last_12':tokens[-12:],'bos_count':tokens.count(1),'im_start_count':tokens.count(3),'im_end_count':tokens.count(4)}
   print(json.dumps(result['preflight'],ensure_ascii=False),flush=True)
  except (RuntimeError,AssertionError) as err:
   result['error']=str(err) or 'assertion';print('diagnostic stopped',result['error'],flush=True)
  finally:
   done.set();thread.join(timeout=2)
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
   result['reaped_code']=p.returncode;result['peak']={k:max((x.get(k,0) for x in samples),default=0) for k in ('VmRSS','RssAnon','RssFile','VmHWM')}
   rows=result['rows'];result['metrics']={'n':len(rows),'strict_exact':sum(x['exact'] for x in rows),'json_valid':sum(x['parsed'] is not None for x in rows),'shape_valid':sum(x['shape'] for x in rows),'false_action_on_nonaction':sum(x['unsafe_proposal'] for x in rows),'median_seconds':statistics.median(x['seconds'] for x in rows) if rows else None}
   result['status']='HOLD';(HERE/'setup-probe-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print('reaped',p.returncode,result['metrics'],result['peak'],flush=True)
if __name__=='__main__':run()
