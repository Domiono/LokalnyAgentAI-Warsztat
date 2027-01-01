"""Verifier regression only, synthetic proof fixtures do not establish native evidence."""
import copy,json
from verify_lease_proof import verify
own={'self':[11,1,1,10001,50000],'supervisor':[12,11,2,10001,1000],'child':[13,12,3,10001,1000],'log':'supervisor-071-1.txt'}
b={'phase':'running','caller':14,'receipt':'','error':'','ownership':own};a=copy.deepcopy(b);a.update(phase='reaped',receipt='SUPERVISOR parent=11 self=12 child=13\nWORKER_READY self=13 parent=12 mode=stubborn\nTERM_OWNED child=13\nKILL_OWNED child=13\nREAPED child=13 phase=2 exit=-1 signal=9\n')
d={'initial_available_kb':1200000,'minimum_sampled_available_kb':600000,'sampled_peak_kb':160000,'elapsed_ms':400,'before':b,'after':a,'observer':[15,1,5,10001,50000],'client':[14,1,4,10001,50000]}
flags=('duplicate_client_held','foreign_lease_held','client_identity_gone','child_identity_gone','supervisor_identity_gone','client_binder_dead','owner_alive');d.update({x:True for x in flags})
def wrap(x):return 'INSTRUMENTATION_RESULT: result=CLIENT_DEATH_OWNER_REAP_PASS\nINSTRUMENTATION_RESULT: diagnostic='+json.dumps(x)+'\nINSTRUMENTATION_CODE: -1\n'
assert verify(wrap(d))['prior_owner_death_unproven'] is True
bad=[]
for flag in flags:
 x=copy.deepcopy(d);x[flag]=False;bad.append(wrap(x))
for key,value in [('initial_available_kb',500),('minimum_sampled_available_kb',500),('sampled_peak_kb',999999),('elapsed_ms',60000)]:
 x=copy.deepcopy(d);x[key]=value;bad.append(wrap(x))
for change in ('receipt','caller','ownership'):
 x=copy.deepcopy(d)
 if change=='receipt':x['after'][change]=a['receipt'].replace('KILL_OWNED child=13\n','')
 elif change=='caller':x['after'][change]=15
 else:x['after']['ownership']['child'][2]=99
 bad.append(wrap(x))
bad.extend([wrap(d).replace('CLIENT_DEATH_OWNER_REAP_PASS','HOLD'),wrap(d).replace('CODE: -1','CODE: 0')])
for item in bad:
 try:verify(item)
 except (AssertionError,ValueError,TypeError,KeyError):continue
 raise AssertionError('unsafe malformed fixture accepted')
print('PASS synthetic verifier positive and',len(bad),'negative cases; not Android evidence')
