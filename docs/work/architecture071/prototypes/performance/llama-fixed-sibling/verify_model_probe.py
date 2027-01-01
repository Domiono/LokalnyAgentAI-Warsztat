"""Strict actual instrumentation proof, no synthetic success in hosted gate."""
import json,re,sys
from pathlib import Path
KEYS={'generation','mode','phase','owner','wrapper','child','wrapper_exit','receipt','engine_log','native_waitpid','wrapper_gone','child_gone','owner_alive','elapsed_ms','fixture_bytes'}
def verify(text):
 assert re.search(r'^INSTRUMENTATION_RESULT: result=PINNED_NO_MODEL_OWNER_PASS\r?$',text,re.M)
 assert re.search(r'^INSTRUMENTATION_CODE: -1\r?$',text,re.M) and not re.search(r'^INSTRUMENTATION_RESULT: error=',text,re.M)
 m=re.findall(r'^INSTRUMENTATION_RESULT: diagnostic=(.+)$',text,re.M);assert len(m)==1
 d=json.loads(m[0]);assert set(d)=={'initial_available_kb','minimum_sampled_available_kb','sampled_peak_kb','cases'}
 assert all(type(d[k])is int for k in ('initial_available_kb','minimum_sampled_available_kb','sampled_peak_kb')) and d['initial_available_kb']>=1048576 and 524288<=d['minimum_sampled_available_kb']<=d['initial_available_kb'] and 0<d['sampled_peak_kb']<=393216
 assert len(d['cases'])==2
 generations=set();identities=set();owner=None
 for r,mode,exitval in zip(d['cases'],['version','invalid'],[0,1]):
  assert set(r)==KEYS and r['mode']==mode and r['phase']=='reaped' and r['wrapper_exit']==exitval and type(r['wrapper_exit'])is int
  assert re.fullmatch('[a-f0-9]{32}',r['generation']) and r['generation'] not in generations;generations.add(r['generation'])
  o,w,c=[r[k] for k in ('owner','wrapper','child')]
  for i in [o,w,c]:assert len(i)==5 and all(type(x)is int for x in i) and i[0]>1 and i[1]>0 and i[2]>0 and i[3]>=10000 and i[4]>0
  if owner is None:owner=o
  assert o[:4]==owner[:4] and len({o[0],w[0],c[0]})==3 and o[3]==w[3]==c[3] and w[1]==o[0] and c[1]==w[0]
  assert tuple(w[:4]) not in identities and tuple(c[:4]) not in identities;identities.update([tuple(w[:4]),tuple(c[:4])])
  assert d['sampled_peak_kb']>=sum(i[4] for i in (o,w,c))
  for k in ('native_waitpid','wrapper_gone','child_gone','owner_alive'):assert r[k] is True
  assert type(r['elapsed_ms'])is int and 0<r['elapsed_ms']<=15000 and r['fixture_bytes']==(4 if mode=='invalid' else 0)
  g=r['generation'];expected=f'SPAWN gen={g} mode={mode} parent={o[0]} self={w[0]} child={c[0]}\nGO gen={g} child={c[0]}\nREAPED gen={g} child={c[0]} phase=0 exit={exitval} signal=0\n'
  assert r['receipt']==expected
  log=r['engine_log'];assert isinstance(log,str) and 0<len(log.encode())<=65536 and 'synthetic' not in log and 'CANNOT LINK EXECUTABLE' not in log and 'model loaded' not in log and "couldn't bind HTTP server socket" not in log and 'exiting due to HTTP server error' not in log
  if mode=='version':assert log=='version: 1.2.0-dev (build 1, commit 7b923e6)\nbuilt with Clang 19.0.1 for Android x86_64\n'
  else:assert "invalid magic characters: 'NOPE', expected 'GGUF'" in log and 'exiting due to model loading error' in log
 return {'status':'PASS_actual_pinned_x86_server_no_weights_owner_waitpid','proof':d,'arm64_runtime':False,'physical_s25':False,'owner_death_unproven':True}
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1]).read_text()),indent=2,sort_keys=True))
