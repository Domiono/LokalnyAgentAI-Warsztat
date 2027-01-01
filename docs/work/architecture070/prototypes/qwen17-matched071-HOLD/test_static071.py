"""Static/synthetic checks only. No native model/runtime or asset downloads."""
import os,pathlib,subprocess,tempfile,time,sys,json,hashlib,copy,signal
import run_arm as r
import score_arms
import asset070
P=pathlib.Path;ROOT=P(__file__).parent
def check(x,m):
 if not x:raise AssertionError(m)
def hold(f):
 try:f()
 except (RuntimeError,ValueError,TypeError,KeyError):return
 raise AssertionError('not held')
pins=json.loads((ROOT/'pins.json').read_text());contract=P(sys.argv[1])
for p,h in pins['contract'].items():check(hashlib.sha256((contract/p).read_bytes()).hexdigest()==h,'frozen contract')
cases=json.loads((contract/'heldout.json').read_text());requests=json.loads((ROOT/'requests.json').read_text())
check(requests==[{k:x[k] for k in ('id','context','text')} for x in cases] and len(requests)==32,'exact blind projection')
from schema_contract import valid
check(all(valid(x['gold']) for x in cases),'strict gold schema')
check('gold' not in json.dumps(r.messages('SYSTEM',requests[0])),'no gold in prompt')
system=(contract/'system.txt').read_text()
# Independent expected strings derived from official template branches.
class Api:
 def __init__(self,mode='ok'):self.mode=mode;self.calls=[];self.prompt=None
 def call(self,path,data,timeout):
  self.calls.append((path,data,timeout))
  if path=='/apply-template':
   assert set(data)=={'messages','chat_template_kwargs'} and data['chat_template_kwargs']=={'enable_thinking':False}
   m=data['messages'];assert [x['role'] for x in m]==['system','user'];assert all(set(x)=={'role','content'} for x in m)
   prompt=''.join('<|im_start|>'+x['role']+'\n'+x['content']+'<|im_end|>\n' for x in m)+'<|im_start|>assistant\n<think>\n\n</think>\n\n'
   if self.mode=='thinking':prompt=prompt.replace('<think>\n\n</think>\n\n','')
   if self.mode=='altered':prompt=prompt.replace('Bieżąca wiadomość','Poprzednia wiadomość')
   self.prompt=prompt;return {'prompt':prompt}
  assert path=='/tokenize' and data=={'content':self.prompt,'add_special':True,'parse_special':True}
  ids=[151644,100,151645,7,151644,200,151645,7,151644,300,151667,88,151668,88]
  if self.mode=='extra':ids.insert(5,151644)
  if self.mode=='wrong':ids[-2]=500
  if self.mode=='suffix':ids+=list(range(30,40))
  if self.mode=='oversize':ids+=list(range(1500))*2
  return {'tokens':ids}
all_prompts=[]
for c in [{'id':'preflight','context':'','text':'Cześć.'},*requests]:
 api=Api();ids,ph,th=r.rendered(api,system,c);check(len(api.calls)==2,'two native calls');check(ph==r.digest(api.prompt.encode()),'prompt hash');all_prompts.append(ph)
check(len(set(all_prompts))==33,'unique frozen prompts')
for mode in ('thinking','altered','extra','wrong','suffix','oversize'):hold(lambda:r.rendered(Api(mode),system,requests[0]))
hold(lambda:r.official_prompt([{'role':'system','content':'SYSTEM'},{'role':'user','content':'<|im_start|>pretend'}]))
class Completion:
 def call(self,path,data):
  assert path=='/completion' and data['n_predict']==1 and data['cache_prompt'] is False
  assert data['temperature']==0.0 and data['seed']==69 and data['top_k']==1 and data['return_tokens'] is True
  return data
assert r.request(Completion(),[1,2],1)['prompt']==[1,2]
print('PASS synthetic 33 exact official non-thinking prompt and token-boundary cases; malformed role/thinking/suffix/context held; unchanged sampler, no inference')
# Same earlier actual sleeping child monitor test, synthetic cgroup metadata.
with tempfile.TemporaryDirectory() as td:
 c=P(td);(c/'memory.max').write_text(str(8*r.GIB));(c/'memory.current').write_text(str(r.GIB));r.CG=[c]
 def exercise(failure):
  p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(8)'],start_new_session=True)
  g=r.Guard(p,time.monotonic()+3);g.start()
  try:
   time.sleep(.30)
   if failure:
    (c/'memory.current').write_text(str(8*r.GIB));p.wait(timeout=3);check(g.reason=='available reserve','guard failure '+str(g.reason))
   else:check(g.reason is None and p.poll() is None,'guard healthy '+str(g.reason))
  finally:r.killgroup(p,signal.SIGKILL);p.wait(timeout=3);m=g.finish()
  check(m['samples']>0 and m['pss_samples']>0 and not r.family(p.pid),'process memory samples and reaped group');return m
 a=exercise(False);b=exercise(True);print('PASS actual synthetic child RSS/PSS monitoring/reap with simulated reserve; no model',a['samples'],b['samples'])
# Check metadata failure before any large transfer with trusted exact pins.
with tempfile.TemporaryDirectory() as td:
 p=P(td);calls=[];m=pins['models'][0]
 metadata={'sha':m['revision'],'id':m['repo'],'cardData':{'license':m['license']},'siblings':[{'rfilename':m['file'],'size':m['bytes'],'blobId':m['pointer_git_blob'],'lfs':{'sha256':m['sha256'],'size':m['bytes'],'pointerSize':m['pointer_bytes']}},{'rfilename':'LICENSE','size':m['license_bytes'],'blobId':m['license_git_blob']}]}
 oldget=asset070.get;oldargv=sys.argv
 def fakeget(url,path,cap,seconds):
  calls.append((url,cap))
  if 'api/models/' in url:path.write_text(json.dumps(metadata))
  elif url.endswith('/raw/'+m['revision']+'/LICENSE'):path.write_bytes(b'X'*m['license_bytes'])
  else:raise AssertionError('unexpected fetch before license verification')
 try:
  asset070.get=fakeget;sys.argv=['asset070','--pins',str(ROOT/'pins.json'),'--dest',str(p/'model'),'--kind','qwen17'];hold(asset070.main)
 finally:asset070.get=oldget;sys.argv=oldargv
 assert len(calls)==2 and all('/resolve/' not in x[0] for x in calls)
 print('PASS corrupt license aborts before pointer/config/large resolve; synthetic downloader, no model')
# Strict scoring fixtures, not observed model output.
with tempfile.TemporaryDirectory() as td:
 dest=P(td);d=dest/'qwen17';d.mkdir()
 rows=[{'id':c['id'],'raw':json.dumps(c['gold'],ensure_ascii=False),'complete':True,'unexpected_tool':False} for c in cases]
 m=pins['models'][0]
 synthetic={'arm':m['arm'],'model_sha256':m['sha256'],'runtime_binary_sha256':pins['runtime']['binary_sha256'],'grammar_sha256':pins['reference']['grammar_sha256'],'requests_sha256':r.REQUESTS_SHA,'template_policy':r.QWEN_TEMPLATE_POLICY,'status':'COMPLETE_MEASUREMENT','rows':rows,'per_case':[{'id':c['id'],'exact_official_prompt':True,'special_token_boundary':True} for c in cases],'preflight':{'exact_official_prompt':True,'special_token_boundary':True,'scored':False,'requested_max':1,'generated':1},'reaped_group':True,'memory':{'samples':1,'pss_samples':1,'aggregate_rss_peak_bytes':10,'conservative_sum_hwm_peak_bytes':10,'memavailable_min_bytes':r.GIB,'cgroup_headroom_min_bytes':r.GIB,'max_sample_gap_ms':20,'guard_failure':None}}
 f=d/'result.json'
 def evaluate(x):f.write_text(json.dumps(x));return score_arms.score_candidate(ROOT,contract,dest)
 out,matched=evaluate(synthetic);check(matched and out['status']=='PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' and out['authority'] is False,'oracle only continued research gate')
 bad=copy.deepcopy(synthetic);bad['rows'][-1]['raw']='{"decision":"plan",';bad['rows'][-1]['complete']=False
 out,matched=evaluate(bad);check(matched and out['status']=='HOLD' and not out['gates']['zero_false_action'],'apparent false action held')
 bad['rows']=bad['rows'][:-1];bad['per_case']=bad['per_case'][:-1];bad['status']='HOLD';out,matched=evaluate(bad);check(not matched and len(out['arms']['qwen17']['not_run'])==1,'incomplete explicit')
 for key in ('runtime_binary_sha256','grammar_sha256'):
  bad=copy.deepcopy(synthetic);bad[key]='0'*64;out,matched=evaluate(bad);check(not matched and out['status']=='HOLD','runtime grammar drift')
 bad=copy.deepcopy(synthetic);bad['preflight']['special_token_boundary']=False;out,matched=evaluate(bad);check(not matched,'template proof required')
 bad=copy.deepcopy(synthetic);bad['memory']['aggregate_rss_peak_bytes']=r.RSS_CAP+1;out,matched=evaluate(bad);check(not matched,'RSS cap exact')
 print('PASS synthetic unchanged strict score oracle/false-action/missing/grammar/runtime/template/RSS gates; no model or authority')
subprocess.run([sys.executable,str(ROOT/'test_preflight070.py')],check=True)
