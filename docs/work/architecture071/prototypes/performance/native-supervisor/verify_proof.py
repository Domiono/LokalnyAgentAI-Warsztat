"""Independent actual instrumentation verifier. No fake gold or guessed result."""
import json,re,sys
from pathlib import Path
s=Path(sys.argv[1]).read_text()
assert re.search(r'^INSTRUMENTATION_RESULT: result=SUPERVISOR071_NATIVE_PASS$',s,re.M)
assert re.search(r'^INSTRUMENTATION_CODE: -1$',s,re.M)
m=re.search(r'^INSTRUMENTATION_RESULT: proof=(.+)$',s,re.M);assert m
p=json.loads(m[1])
assert p['initial_available_kb']>=524288 and p['sampled_peak_aggregate_vmhwm_kb']<=262144 and p['minimum_sampled_available_kb']>=262144
expected=['java_term_stubborn','eof_normal','eof_stubborn','parent_death','supervisor_hard_death']
assert [x['case'] for x in p['events']]==expected
seen=set()
for e in p['events']:
 o=e['ownership'];me,supervisor,child=[o[n] for n in ('self','supervisor','child')]
 assert len(me)==len(supervisor)==len(child)==5
 assert me[0]!=supervisor[0]!=child[0] and me[0]!=child[0]
 assert supervisor[1]==me[0] and child[1]==supervisor[0] and me[3]==supervisor[3]==child[3]>=10000
 for x in (supervisor,child):
  ident=(x[0],x[2]);assert ident not in seen;seen.add(ident)
 log=e['receipt'];q=e['case']
 assert f'SUPERVISOR parent={me[0]} self={supervisor[0]} child={child[0]}' in log
 assert f'WORKER_READY self={child[0]} parent={supervisor[0]}' in log
 if q=='supervisor_hard_death':
  assert f'QA_SELF_CRASH self={supervisor[0]}' in log and 'REAPED child=' not in log
 else:
  force=q!='eof_normal'
  assert f'TERM_OWNED child={child[0]}' in log and ('KILL_OWNED child=' in log)==force
  assert f'REAPED child={child[0]} phase={2 if force else 1} exit=-1 signal={9 if force else 15}' in log
 if q=='parent_death':assert e['binder_death'] is True
 assert 'UNCERTAIN' not in log
print(json.dumps({'status':'PASS_actual_app_private_synthetic','cases':expected,'proof':p,'arm64_runtime':False,'physical_s25':False},indent=2))
