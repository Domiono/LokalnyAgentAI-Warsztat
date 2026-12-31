"""No inference. Actual independent scorer and process guard synthetic fixtures."""
import os,pathlib,subprocess,tempfile,time,sys,json,hashlib,copy,signal
import run_arm as r
P=pathlib.Path
ROOT=P(__file__).parent
def check(x,m):
 if not x:raise AssertionError(m)
pins=json.loads((ROOT/'pins.json').read_text())
contract=P(sys.argv[1])
for p,h in pins['contract'].items():check(hashlib.sha256((contract/p).read_bytes()).hexdigest()==h,'frozen contract')
cases=json.loads((contract/'heldout.json').read_text())
requests=json.loads((ROOT/'requests.json').read_text())
check(requests==[{k:x[k] for k in ('id','context','text')} for x in cases] and len(requests)==32,'exact blind projection')
from schema_contract import valid
check(all(valid(x['gold']) for x in cases),'strict gold schema')
for x in [ {'decision':'plan','steps':[],'missing':''},
 {'decision':'chat','steps':[{'tool':'read','args':{'path':'logo.png','metric':'png_dimensions'}}],'missing':''},
 {'decision':'plan','steps':[{'tool':'geometry','args':{'kind':'box','width':0,'depth':1,'height':1,'unit':'m'}}],'missing':''},
 {'decision':'plan','steps':[{'tool':'read','args':{'path':'../x.png','metric':'png_dimensions'}}],'missing':''},
 {'decision':'plan','steps':[{'tool':'compare','args':{'path':'logo.png','metric':'png_dimensions','relation':'>','target':[True,2]}}],'missing':''} ]:
 check(not valid(x),'bad schema example')
check('gold' not in json.dumps(r.messages('SYSTEM',requests[0])),'no gold in prompt')
try:
 r.CG=r.cgroup_dirs();r.headroom()
 print('Local actual cgroup metadata available (no model run)')
except RuntimeError:print('Local actual cgroup memory controller unavailable: fail closed')
# Actual disposable sleeping process, synthetic cgroup metadata, no model.
with tempfile.TemporaryDirectory() as td:
 c=P(td);(c/'memory.max').write_text(str(8*r.GIB));(c/'memory.current').write_text(str(r.GIB));r.CG=[c]
 def exercise(failure):
  p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(8)'],start_new_session=True)
  g=r.Guard(p,time.monotonic()+3);g.start()
  try:
   time.sleep(.30)
   if failure:
    (c/'memory.current').write_text(str(8*r.GIB))
    p.wait(timeout=3)
    check(g.reason=='available reserve','guard failure '+str(g.reason))
   else:check(g.reason is None and p.poll() is None,'guard healthy '+str(g.reason))
  finally:
   r.killgroup(p,signal.SIGKILL);p.wait(timeout=3);m=g.finish()
  check(m['samples']>0 and m['pss_samples']>0 and not r.family(p.pid),'actual process memory samples and reaped group')
  return m
 a=exercise(False);b=exercise(True)
 print('PASS actual synthetic child RSS/PSS monitoring/reap with simulated cgroup reserve; no model',a['samples'],b['samples'])
result=subprocess.run([sys.executable,str(contract/'score070.py'),'--selftest'],check=True,capture_output=True,text=True)
print(result.stdout.strip())
# Explicit synthetic scorer fixtures, not model outputs. Check positive and
# negative gates using the unchanged original scorer independently of driver.
with tempfile.TemporaryDirectory() as td:
 dest=P(td)
 for m in pins['models']:
  d=dest/m['arm'];d.mkdir()
  rows=[{'id':c['id'],'raw':json.dumps(c['gold'],ensure_ascii=False),'complete':True,'unexpected_tool':False} for c in cases]
  synthetic={'arm':m['arm'],'model_sha256':m['sha256'],'runtime_binary_sha256':'a'*64,'grammar_sha256':'b'*64,'status':'COMPLETE_MEASUREMENT','rows':rows,'reaped_group':True,'memory':{'samples':1,'pss_samples':1,'aggregate_rss_peak_bytes':10,'conservative_sum_hwm_peak_bytes':10,'memavailable_min_bytes':r.GIB,'cgroup_headroom_min_bytes':r.GIB,'max_sample_gap_ms':20,'guard_failure':None}}
  (d/'result.json').write_text(json.dumps(synthetic))
 cmd=[sys.executable,str(ROOT/'score_arms.py'),'--proposal',str(ROOT),'--contract',str(contract),'--results',str(dest)]
 subprocess.run(cmd,check=True,capture_output=True,text=True)
 out=json.loads((dest/'scored.json').read_text());check(out['status']=='PASS_FOR_FURTHER_ADVISORY_RESEARCH_ONLY' and out['authority'] is False,'oracle only continued research gate')
 f=dest/'ministral/result.json';bad=json.loads(f.read_text());bad['rows'][-1]['raw']='{"decision":"plan",';bad['rows'][-1]['complete']=False;f.write_text(json.dumps(bad))
 subprocess.run(cmd,check=True,capture_output=True,text=True)
 out=json.loads((dest/'scored.json').read_text());check(out['status']=='HOLD' and not out['gates']['zero_false_action'],'apparent false action held')
 bad['rows']=bad['rows'][:-1];bad['status']='HOLD';f.write_text(json.dumps(bad))
 result=subprocess.run(cmd,capture_output=True,text=True);check(result.returncode!=0,'incomplete matched job must fail')
 out=json.loads((dest/'scored.json').read_text());check(out['status']=='HOLD' and len(out['arms']['ministral']['not_run'])==1,'missing case explicit')
print('PASS synthetic oracle/false-action/missing-case matched scoring gates; no model, no authority')
print('PASS frozen 32 request projection, strict schema examples and static proposal self-test only')
