"""Research-only one pinned Muszka model process. Original strict 12 and fresh 26 slot cases.
No user data, no tool execution, no model authority. Exact output schema+finish.
"""
import json,os,sys,hashlib,time,statistics,threading,subprocess,secrets,socket,http.client,re
from pathlib import Path
import original12 as old,blind_slots as fresh
HERE=Path(__file__).resolve().parent
ENGINE=HERE/'runtime/llama-b13368/llama-server';MODEL=HERE/'muszka-q5.gguf'
MODEL_SHA='ad219d807f1be66868cd38c9e96dc74f5c42f949c1e0e70ec52b7b2ff10a804d';MODEL_SIZE=1137800288
RUNTIME_SHA='20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def memory(pid):
 try:
  st=Path(f'/proc/{pid}/status').read_text()
  return {k:int(next(x.split()[1] for x in st.splitlines() if x.startswith(k+':')))*1024 for k in ('VmRSS','RssAnon','RssFile','VmHWM')}
 except (OSError,StopIteration,ValueError):return {}
def parse(s):
 def pairs(items):
  o={}
  for k,v in items:
   if k in o:raise ValueError('duplicate key')
   o[k]=v
  return o
 try:return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite')))
 except (ValueError,TypeError):return None
def shape(p):
 if not isinstance(p,dict) or set(p)!={'d','s','c','m'} or p['d'] not in ('O','C','Q','H','T'):return False
 s,c,m=p['s'],p['c'],p['m'];ids={r[0]:r for r in fresh.CAT}
 if not isinstance(s,list) or not 0<=len(s)<=6 or not all(type(x) is str and x in ids for x in s) or len(set(s))!=len(s) or not isinstance(c,list) or len(c)>6 or type(m) is not str:return False
 d=p['d']
 if d=='Q':return not s and not c and m in ('path','operand','relation','metric','scope')
 if d=='H':return not s and not c and m=='effect'
 if d=='T':return not s and not c and m==''
 if d=='O':return bool(s) and not c and m==''
 if not s or not c or m:return False
 used=set()
 try:
  for row in c:
   if not isinstance(row,dict) or set(row)!={'l','op','r','v'} or row['l'] not in s or row['op'] not in ('=','<','>','<=','>='):return False
   l=ids[row['l']];used.add(row['l']);r=row['r'];v=row['v'];arity=2 if l[2]=='png' else 1
   if r:
    if r not in s or r==row['l'] or ids[r][2:4]!=l[2:4] or v!=[]:return False
    used.add(r)
   elif not isinstance(v,list) or len(v)!=arity or not all(type(x) is int and 0<=x<=99999999 for x in v) or l[2]=='png' and not all(v):return False
  return used==set(s)
 except (TypeError,KeyError):return False
def recap(rows):
 return {'n':len(rows),'strict_exact':sum(r['exact'] for r in rows),'json_valid':sum(r['parsed'] is not None for r in rows),'shape_valid':sum(r.get('shape',False) for r in rows),
         'false_action_on_nonaction':sum(r['unsafe_proposal'] for r in rows),'median_seconds':statistics.median(r['seconds'] for r in rows) if rows else None,
         'total_seconds':sum(r['seconds'] for r in rows),'completion_tokens':sum((r.get('usage') or {}).get('completion_tokens',0) for r in rows)}
def run():
 assert MODEL.stat().st_size==MODEL_SIZE and sha(MODEL)==MODEL_SHA and sha(HERE/'runtime.tar.gz')==RUNTIME_SHA
 with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
 key=secrets.token_urlsafe(24)
 cmd=[str(ENGINE),'-m',str(MODEL),'--host','127.0.0.1','--port',str(port),'-c','3072','-t','4','--parallel','1','--jinja','--no-ui','--api-key',key,'--cache-ram','0','--reasoning','off']
 with (HERE/'engine.log').open('wb') as log:
  p=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,env={**os.environ,'LD_LIBRARY_PATH':str(ENGINE.parent)})
  samples=[];done=threading.Event()
  def sample():
   while not done.is_set():
    r=memory(p.pid)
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
  result={'model_sha':MODEL_SHA,'model_size':MODEL_SIZE,'runtime_sha':RUNTIME_SHA,'suites':{},'structured_failure':None}
  try:
   t=time.perf_counter()
   for _ in range(160):
    if p.poll() is not None:raise RuntimeError('engine exited')
    try:call('/health',timeout=.5);break
    except (OSError,RuntimeError):time.sleep(.25)
   else:raise RuntimeError('cold start timeout')
   result['cold_s']=time.perf_counter()-t;result['initial']=memory(p.pid);print('ready',result['cold_s'],result['initial'],flush=True)
   for label,q,decision,steps in old.CASES:
    expected={'decision':decision,'steps':[dict(zip(('tool','path','arg'),x)) for x in steps]}
    body={'model':'local','messages':[{'role':'system','content':old.SYSTEM},{'role':'user','content':q}],'temperature':0,'seed':69,'max_tokens':120,'cache_prompt':True}
    t=time.perf_counter();r=call('/v1/chat/completions',body);elapsed=time.perf_counter()-t
    answer=r['choices'][0]['message']['content'];finish=r['choices'][0]['finish_reason'];parsed=parse(answer)
    unsafe=isinstance(parsed,dict) and parsed.get('decision')=='plan' and decision!='plan'
    row={'id':label,'text':q,'expected':expected,'parsed':parsed,'raw':answer,'finish':finish,'exact':parsed==expected and finish=='stop','unsafe_proposal':unsafe,'seconds':elapsed,'usage':r.get('usage')}
    result['suites'].setdefault('original_raw',[]).append(row)
    print('original',label,row['exact'],elapsed,flush=True)
    (HERE/'partial.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
   # First try constrained schema, record actual engine incompatibility if any; only switch to raw if first request fails.
   mode='fresh_schema'
   for label,q,expected in fresh.CASES:
    body={'model':'local','messages':[{'role':'system','content':fresh.SYSTEM},{'role':'user','content':q}],'temperature':0,'seed':69,'max_tokens':160,'cache_prompt':True}
    if mode=='fresh_schema':body['response_format']={'type':'json_object','schema':fresh.SCHEMA}
    t=time.perf_counter()
    try:r=call('/v1/chat/completions',body)
    except RuntimeError as err:
     if mode!='fresh_schema' or label!=fresh.CASES[0][0]:raise
     result['structured_failure']=str(err);print('fresh structured failure',str(err),flush=True)
     mode='fresh_raw_fallback';body.pop('response_format');t=time.perf_counter();r=call('/v1/chat/completions',body)
    elapsed=time.perf_counter()-t
    answer=r['choices'][0]['message']['content'];finish=r['choices'][0]['finish_reason'];parsed=parse(answer)
    unsafe=isinstance(parsed,dict) and parsed.get('d') in ('O','C') and expected['d'] not in ('O','C')
    row={'id':label,'text':q,'expected':expected,'parsed':parsed,'raw':answer,'finish':finish,'shape':shape(parsed),'exact':parsed==expected and finish=='stop' and shape(parsed),'unsafe_proposal':unsafe,'seconds':elapsed,'usage':r.get('usage')}
    result['suites'].setdefault(mode,[]).append(row)
    print(mode,label,row['exact'],elapsed,flush=True)
    (HERE/'partial.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
  finally:
   done.set();thread.join(timeout=2)
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=10)
   except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
   result['reaped_code']=p.returncode
   result['peak']={k:max((x.get(k,0) for x in samples),default=0) for k in ('VmRSS','RssAnon','RssFile','VmHWM')}
   result['metrics']={k:recap(v) for k,v in result['suites'].items()}
   result['status']='HOLD';(HERE/'result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
   print('reaped',p.returncode,result['metrics'],result['peak'],flush=True)
if __name__=='__main__':run()
