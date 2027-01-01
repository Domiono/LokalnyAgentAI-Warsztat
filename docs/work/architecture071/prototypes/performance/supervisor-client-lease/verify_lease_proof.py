"""Independent strict instrumentation evidence verifier for distinct client-death gate."""
import json,re,sys
from pathlib import Path
def verify(text):
 assert re.search(r'^INSTRUMENTATION_RESULT: result=CLIENT_DEATH_OWNER_REAP_PASS\r?$',text,re.M)
 assert re.search(r'^INSTRUMENTATION_CODE: -1\r?$',text,re.M)
 assert not re.search(r'^INSTRUMENTATION_RESULT: error=',text,re.M)
 m=re.findall(r'^INSTRUMENTATION_RESULT: diagnostic=(.+)$',text,re.M);assert len(m)==1
 d=json.loads(m[0]);assert d['initial_available_kb']>=1048576 and d['minimum_sampled_available_kb']>=524288 and 0<d['sampled_peak_kb']<=393216 and 0<d['elapsed_ms']<=30000
 for flag in ('duplicate_client_held','foreign_lease_held','client_identity_gone','child_identity_gone','supervisor_identity_gone','client_binder_dead','owner_alive'):assert d[flag] is True,flag
 before,after=d['before'],d['after'];assert before['phase']=='running' and after['phase']=='reaped' and before['receipt']==before['error']==after['error']==''
 own=before['ownership'];assert own==after['ownership'];observer,client,owner,supervisor,child=[d['observer'],d['client'],own['self'],own['supervisor'],own['child']]
 for ident in (observer,client,owner,supervisor,child):assert len(ident)==5 and all(type(x)is int for x in ident) and ident[0]>1 and ident[1]>0 and ident[2]>0 and ident[3]>=10000 and ident[4]>0
 assert len({i[0] for i in (observer,client,owner,supervisor,child)})==5 and len({i[3] for i in (observer,client,owner,supervisor,child)})==1
 assert d['sampled_peak_kb']>=sum(i[4] for i in (observer,client,owner,supervisor,child))
 assert before['caller']==after['caller']==client[0] and supervisor[1]==owner[0] and child[1]==supervisor[0]
 log=after['receipt'];lines=log.splitlines();assert 'UNCERTAIN' not in log and len(lines)==5
 expected=[f'SUPERVISOR parent={owner[0]} self={supervisor[0]} child={child[0]}',f'WORKER_READY self={child[0]} parent={supervisor[0]} mode=stubborn',f'TERM_OWNED child={child[0]}',f'KILL_OWNED child={child[0]}',f'REAPED child={child[0]} phase=2 exit=-1 signal=9']
 assert set(lines[:2])==set(expected[:2]) and lines[2:]==expected[2:]
 return {'status':'PASS_actual_separate_client_death_surviving_owner','arm64_runtime':False,'physical_s25':False,'prior_owner_death_unproven':True,'proof':d}
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1]).read_text()),indent=2,sort_keys=True))
