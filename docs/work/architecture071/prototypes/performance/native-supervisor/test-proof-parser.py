import json,tempfile,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).parent
cases=['java_term_stubborn','eof_normal','eof_stubborn','parent_death','supervisor_hard_death']
events=[]
for i,c in enumerate(cases):
 me=[100,1,1,10000,500];sup=[200+i,100,100+i,10000,500];ch=[300+i,200+i,200+i,10000,500]
 if c=='parent_death':me[0]=101;sup[1]=101
 log=f'SUPERVISOR parent={me[0]} self={sup[0]} child={ch[0]}\nWORKER_READY self={ch[0]} parent={sup[0]} mode=stubborn\n'
 if c=='supervisor_hard_death':log+=f'QA_SELF_CRASH self={sup[0]}\n'
 else:
  force=c!='eof_normal';log+=f'TERM_OWNED child={ch[0]}\n'+(f'KILL_OWNED child={ch[0]}\n' if force else '')+f'REAPED child={ch[0]} phase={2 if force else 1} exit=-1 signal={9 if force else 15}\n'
 events.append({'case':c,'ownership':{'self':me,'supervisor':sup,'child':ch},'receipt':log,'binder_death':c=='parent_death'})
p={'initial_available_kb':1000000,'minimum_sampled_available_kb':500000,'sampled_peak_aggregate_vmhwm_kb':10000,'events':events}
def check(value,expect,end=-1):
 with tempfile.TemporaryDirectory() as d:
  f=Path(d)/'synthetic.txt';f.write_text('INSTRUMENTATION_RESULT: result=SUPERVISOR071_NATIVE_PASS\nINSTRUMENTATION_RESULT: proof='+json.dumps(value)+'\nINSTRUMENTATION_CODE: '+str(end)+'\n')
  r=subprocess.run([sys.executable,str(ROOT/'verify_proof.py'),str(f)],capture_output=True,timeout=3)
  assert (r.returncode==0)==expect,r.stderr
import copy
check(p,True)
for mutate in [lambda q:q['events'].pop(),lambda q:q['events'][0]['ownership']['child'].__setitem__(1,999),lambda q:q['events'][3].update(binder_death=False),lambda q:q.update(sampled_peak_aggregate_vmhwm_kb=999999),lambda q:q['events'][0].update(receipt='not reaped')]:
 q=copy.deepcopy(p);mutate(q);check(q,False)
check(p,False,0)
print('PASS synthetic parser 1 valid/6 negative; not actual Android proof')
