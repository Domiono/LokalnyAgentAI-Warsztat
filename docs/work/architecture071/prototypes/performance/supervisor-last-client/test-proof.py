"""OpenSSL signed synthetic fixtures, not native evidence."""
import base64,copy,json,subprocess,tempfile
from pathlib import Path
from verify_last_client import verify
def b64(b):return base64.b64encode(b).decode()
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 def key(name):
  p=d/name
  subprocess.run(['openssl','genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:prime256v1','-out',str(p)],check=True,capture_output=True)
  pub=subprocess.check_output(['openssl','pkey','-in',str(p),'-pubout','-outform','DER'])
  return p,pub
 k,pub=key('q.pem');other=key('other.pem')
 def seal(payload,keys=(k,pub)):
  p,public=keys;raw=json.dumps(payload,separators=(',',':')).encode();sig=subprocess.check_output(['openssl','dgst','-sha256','-sign',str(p)],input=raw)
  return json.dumps({'payload':b64(raw),'signature':b64(sig),'public':b64(public)})
 r={'kind':'ready','nonce':b64(b'x'*32),'client':[100,2,1000,10209,90000],'ownership':{'self':[101,2,1001,10209,91000],'supervisor':[102,101,1002,10209,3000],'child':[103,102,1003,10209,3000],'log':'supervisor-071-123.txt'},'started_service':True,'bind_calls':1,'initial_available_kb':2000000,'minimum_sampled_available_kb':1800000,'sampled_peak_kb':200000}
 f={'kind':'final','nonce':r['nonce'],'ready':r,'status':'PASS','cause':'binder_death','error':'','receipt':'SUPERVISOR parent=101 self=102 child=103\nWORKER_READY self=103 parent=102 mode=stubborn\nTERM_OWNED child=103\nKILL_OWNED child=103\nREAPED child=103 phase=2 exit=-1 signal=9\n','client_binder_dead':True,'client_identity_gone':True,'child_identity_gone':True,'supervisor_identity_gone':True,'owner_alive':True,'started_service':True,'bind_calls':1,'destroyed_before_receipt':False,'minimum_sampled_available_kb':1700000,'sampled_peak_kb':210000,'elapsed_ms':3000}
 b=' PID PPID NAME\n100 2 pl.bob.supervisorprobe:lastclient\n101 2 pl.bob.supervisorprobe:lastowner\n102 101 libbob_owned_supervisor.so\n103 102 libbob_qa_worker.so\n'
 a=' PID PPID NAME\n101 2 pl.bob.supervisorprobe:lastowner\n'
 def go(rr,ff,before=b,after=a,keys=(k,pub),tamper=False):
  (d/'ready').write_text(seal(rr));last=seal(ff,keys)
  if tamper:
   x=json.loads(last);x['signature']=b64(b'x'*70);last=json.dumps(x)
  (d/'final').write_text(last);(d/'before').write_text(before);(d/'after').write_text(after)
  return verify(*(d/n for n in ('ready','final','before','after')))
 assert go(r,f)['status'].startswith('PASS');neg=0
 def reject(fn):
  global neg
  try:fn()
  except (AssertionError,ValueError,subprocess.SubprocessError):neg+=1
  else:raise AssertionError('unsafe accepted')
 for field,val in [('status','HOLD'),('cause','owner_destroyed'),('destroyed_before_receipt',True),('owner_alive',False),('client_binder_dead',False),('bind_calls',2),('sampled_peak_kb',393217),('minimum_sampled_available_kb',524287),('receipt',f['receipt'].replace('KILL_OWNED child=103\n','')),('nonce',b64(b'y'*32)),('child_identity_gone',False),('elapsed_ms',1)]:
  altered=copy.deepcopy(f);altered[field]=val;reject(lambda:go(r,altered))
 reject(lambda:go(r,f,keys=other));reject(lambda:go(r,f,tamper=True));reject(lambda:go(r,f,before=b+'104 2 pl.bob.supervisorprobe\n'));reject(lambda:go(r,f,after=a+'103 102 libbob_qa_worker.so\n'))
 rr=copy.deepcopy(r);rr['ownership']['child'][1]=999;ff=copy.deepcopy(f);ff['ready']=rr;reject(lambda:go(rr,ff))
 print(f'PASS signed fixture + {neg} negatives (synthetic only)')
