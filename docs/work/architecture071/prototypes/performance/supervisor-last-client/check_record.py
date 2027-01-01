"""Reject merged adb exec-out failures; accept only signed exact fixed-kind record shape.
Final verifier remains unchanged and independently validates semantics with both records and shell identities.
"""
import sys
from verify_last_client import open_record,un64
READY={'kind','nonce','client','ownership','started_service','bind_calls','initial_available_kb','minimum_sampled_available_kb','sampled_peak_kb'}
FINAL={'kind','nonce','ready','status','cause','error','receipt','client_binder_dead','client_identity_gone','child_identity_gone','supervisor_identity_gone','owner_alive','started_service','bind_calls','destroyed_before_receipt','minimum_sampled_available_kb','sampled_peak_kb','elapsed_ms'}
def ready(r):
 assert type(r)is dict and set(r)==READY and r['kind']=='ready' and len(un64(r['nonce']))==32
 own=r['ownership'];assert type(own)is dict and set(own)=={'self','supervisor','child','log'} and type(own['log'])is str
 for i in [r['client'],own['self'],own['supervisor'],own['child']]:assert type(i)is list and len(i)==5 and all(type(x)is int for x in i)
 assert type(r['started_service'])is bool and all(type(r[k])is int for k in ('bind_calls','initial_available_kb','minimum_sampled_available_kb','sampled_peak_kb'))
def check(path,kind):
 payload,_=open_record(path)
 if kind=='ready':ready(payload)
 else:
  assert type(payload)is dict and set(payload)==FINAL and payload['kind']=='final' and payload['status'] in ('PASS','HOLD')
  ready(payload['ready']);assert payload['nonce']==payload['ready']['nonce']
  assert all(type(payload[k])is str for k in ('cause','error','receipt'))
  assert all(type(payload[k])is bool for k in ('client_binder_dead','client_identity_gone','child_identity_gone','supervisor_identity_gone','owner_alive','started_service','destroyed_before_receipt'))
  assert all(type(payload[k])is int for k in ('bind_calls','minimum_sampled_available_kb','sampled_peak_kb','elapsed_ms'))
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2] in ('ready','final')
 check(sys.argv[1],sys.argv[2])
