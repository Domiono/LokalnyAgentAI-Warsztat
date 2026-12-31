"""Actual synthetic explicit-typed-confirmation recovery (not automatic semantic success)."""
import sys,time,tempfile,json,hashlib
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'completeness'))
import outcome070 as o
from test_outcome070 import fixtures,snapshot,actual_values
from program_adapters import safe_path
import png_info052,wav_check055,csv_check053
def sha(x):return hashlib.sha256(x).hexdigest()
READ={'png':png_info052.run,'wav':wav_check055.run,'csvstructure':csv_check053.run}
def run():
 started=time.perf_counter();records=[];calls=0
 with tempfile.TemporaryDirectory(prefix='bob-slot-receipt-') as td:
  scope=Path(td)/'scope';other=Path(td)/'outside';fixtures(scope,other);before=snapshot(scope);outside=snapshot(other)
  pid=sha(str(scope.resolve()).encode());w=SimpleNamespace(root=scope,read=lambda p:safe_path(scope,p).read_text(encoding='utf-8'))
  def authorize(project,paths):
   try:return project==pid and all(safe_path(scope,p).is_file() for p in paths)
   except (ValueError,OSError):return False
  def call(s):
   nonlocal calls
   assert s['effect']=='local_read';p=s['args']['path'];path=safe_path(scope,p);old=sha(path.read_bytes());calls+=1
   text=READ[s['tool']](w,p);assert sha(path.read_bytes())==old
   return o.c.step_result(s,'verified',{'step_sha':o.c.digest(s),'source_sha':old,'report_sha':o.c.digest(text)},text)
  def verify(s,r):
   p=safe_path(scope,s['args']['path']);e=r['evidence']
   return e['step_sha']==o.c.digest(s) and e['source_sha']==sha(p.read_bytes()) and e['report_sha']==o.c.digest(r['message']) and all(o.read_values(s['tool'],metric,s['args']['path'],r['message'])==expected for metric,expected in actual_values(p,s['tool']).items())
  def obs(id,path,tool,metric):return dict(id=id,path=path,tool=tool,metric=metric)
  # Explicitly entered typed values in test harness, no model-decoder or blind labels used as authorization.
  examples=[
   ('explicit_ordered_dimensions','observe',[obs('p','tyl.png','png','wymiary'),obs('q','przod.png','png','wymiary')],[],{'p':[12,8],'q':[24,16]}),
   ('explicit_compare','compare',[obs('p','tyl.png','png','wymiary'),obs('q','przod.png','png','wymiary')],[{'lhs':'p','relation':'<','rhs':{'observation':'q'}}],True),
   ('explicit_rate','compare',[obs('w','sekundka.wav','wav','Hz')],[{'lhs':'w','relation':'=','rhs':{'literal':[16000]}}],True),
   ('explicit_multi_metric','observe',[obs('a','metryka.csv','csvstructure','kolumny'),obs('b','metryka.csv','csvstructure','rekordy')],[],{'a':[3],'b':[3]}),
  ]
  for name,mode,observations,criteria,expected in examples:
   spec=dict(goal_sha=sha(name.encode()),project=pid,outcome=mode,observations=observations,criteria=criteria);selected=list(dict.fromkeys(x['path'] for x in observations))
   pre=calls;prepared=o.prepare(spec,selected,spec,authorize);assert prepared['status']=='ready'
   steps=prepared['binding']['plan']['steps'];r={s['id']:call(s) for s in steps};done=o.finalize(prepared,spec,selected,r,verify,authorize)
   assert done['status']=='verified' and (done['all_met'] if mode=='compare' else done['values'])==expected
   records.append(dict(name=name,calls=calls-pre,outcome=done))
  # Independent authority denies different resource/unknown scope/partial plan.
  import copy
  held=0;prior=calls
  for mutate in ('resource','scope','partial','unauthorized'):
   candidate=copy.deepcopy(spec);paths=selected[:];auth=authorize
   if mutate=='resource':candidate['observations'][0]['path']='outside.png'
   elif mutate=='scope':paths=['outside.png']
   elif mutate=='partial':candidate['observations'].pop()
   else:auth=lambda *_:False
   assert o.prepare(spec,paths,candidate,auth)['status']=='needs_input' and calls==prior;held+=1
  assert snapshot(scope)==before and snapshot(other)==outside
 result=dict(explicit_verified=len(records),actual_adapter_calls=calls,held_zero_calls=held,source_unchanged=True,outside_unchanged=True,automatic_actions=0,records=records,elapsed_s=time.perf_counter()-started,status='HOLD')
 (HERE/'receipt-result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='records'},indent=2))
if __name__=='__main__':run()
