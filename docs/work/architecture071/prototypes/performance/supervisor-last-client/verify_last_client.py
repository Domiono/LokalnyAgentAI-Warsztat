"""Strict exact signed owner-generation proof plus shell process observation; no reliance on instrumentation."""
import base64,json,re,subprocess,tempfile,sys
from pathlib import Path
def strict(raw):
 def unique(pairs):
  d={}
  for k,v in pairs:
   assert k not in d,'duplicate JSON member';d[k]=v
  return d
 return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in ()).throw(ValueError(x)))
def un64(s):
 assert isinstance(s,str) and len(s)<=45000
 out=base64.b64decode(s,validate=True);assert base64.b64encode(out).decode()==s
 return out
def open_record(path):
 raw=Path(path).read_bytes();assert 0<len(raw)<=32768
 o=strict(raw);assert set(o)=={'payload','signature','public'}
 data,signature,key=map(un64,[o['payload'],o['signature'],o['public']])
 assert 0<len(data)<=16384 and 60<=len(signature)<=80 and len(key)==91
 # DER SubjectPublicKeyInfo must explicitly name P-256 (prime256v1).
 assert key[:27]==bytes.fromhex('3059301306072a8648ce3d020106082a8648ce3d03010703420004')
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'k.der').write_bytes(key);(p/'d').write_bytes(data);(p/'s').write_bytes(signature)
  subprocess.run(['openssl','pkey','-pubin','-inform','DER','-in',str(p/'k.der'),'-out',str(p/'k.pem')],check=True,capture_output=True,timeout=5)
  subprocess.run(['openssl','dgst','-sha256','-verify',str(p/'k.pem'),'-signature',str(p/'s'),str(p/'d')],check=True,capture_output=True,timeout=5)
 return strict(data),key
def processes(path):
 rows={}
 for line in Path(path).read_text().splitlines():
  m=re.fullmatch(r'\s*(\d+)\s+(\d+)\s+(\S+)\s*',line)
  if m:rows[int(m[1])]=(int(m[2]),m[3])
 return rows
def app_related(rows):
 return {pid:(pp,name) for pid,(pp,name) in rows.items() if name.startswith('pl.bob.supervisorprobe') or name.startswith('libbob_owned_s') or name.startswith('libbob_qa_work')}
def verify(ready_path,final_path,before_path,after_path):
 r,k=open_record(ready_path);f,k2=open_record(final_path);assert k==k2
 assert set(r)=={'kind','nonce','client','ownership','started_service','bind_calls','initial_available_kb','minimum_sampled_available_kb','sampled_peak_kb'}
 assert set(f)=={'kind','nonce','ready','status','cause','error','receipt','client_binder_dead','client_identity_gone','child_identity_gone','supervisor_identity_gone','owner_alive','started_service','bind_calls','destroyed_before_receipt','minimum_sampled_available_kb','sampled_peak_kb','elapsed_ms'}
 assert r['kind']=='ready' and f['kind']=='final' and r['nonce']==f['nonce'] and len(un64(r['nonce']))==32 and r==f['ready']
 assert f['status']=='PASS' and f['cause']=='binder_death' and f['error']==''
 for key in ('client_binder_dead','client_identity_gone','child_identity_gone','supervisor_identity_gone','owner_alive','started_service'):assert f[key] is True,key
 assert r['started_service'] is True and f['destroyed_before_receipt'] is False
 assert type(r['bind_calls']) is int and r['bind_calls']==1 and type(f['bind_calls']) is int and f['bind_calls']==1
 own=r['ownership'];assert set(own)=={'self','supervisor','child','log'} and re.fullmatch(r'supervisor-071-\d+\.txt',own['log'])
 c,o,s,w=[r['client'],own['self'],own['supervisor'],own['child']]
 for i in (c,o,s,w):assert isinstance(i,list) and len(i)==5 and all(type(x)is int for x in i) and i[0]>1 and i[1]>0 and i[2]>0 and i[3]>=10000 and i[4]>0
 assert len({i[0] for i in (c,o,s,w)})==4 and len({i[3] for i in (c,o,s,w)})==1 and s[1]==o[0] and w[1]==s[0]
 for x in (r['initial_available_kb'],r['minimum_sampled_available_kb'],f['minimum_sampled_available_kb'],r['sampled_peak_kb'],f['sampled_peak_kb'],f['elapsed_ms']):assert type(x)is int and x>0
 assert r['initial_available_kb']>=1048576 and 524288<=f['minimum_sampled_available_kb']<=r['minimum_sampled_available_kb']<=r['initial_available_kb']
 assert sum(i[4] for i in (c,o,s,w))<=r['sampled_peak_kb']<=f['sampled_peak_kb']<=393216 and 1000<=f['elapsed_ms']<=30000
 lines=f['receipt'].splitlines();expected=[f'SUPERVISOR parent={o[0]} self={s[0]} child={w[0]}',f'WORKER_READY self={w[0]} parent={s[0]} mode=stubborn',f'TERM_OWNED child={w[0]}',f'KILL_OWNED child={w[0]}',f'REAPED child={w[0]} phase=2 exit=-1 signal=9']
 assert len(lines)==5 and set(lines[:2])==set(expected[:2]) and lines[2:]==expected[2:]
 b=processes(before_path);a=processes(after_path)
 assert set(app_related(b))=={i[0] for i in (c,o,s,w)}
 assert b[c[0]]==(c[1],'pl.bob.supervisorprobe:lastclient') and b[o[0]]==(o[1],'pl.bob.supervisorprobe:lastowner')
 assert b[s[0]][0]==o[0] and b[s[0]][1].startswith('libbob_owned_s') and b[w[0]][0]==s[0] and b[w[0]][1].startswith('libbob_qa_work')
 assert all(i[0] not in a for i in (c,s,w)) and set(app_related(a))<={o[0]}
 if o[0] in a:assert a[o[0]]==b[o[0]]
 return {'status':'PASS_actual_last_client_death_signed_owner_receipt','proof':f,'arm64_runtime':False,'physical_s25':False,'old_owner_death_unproven':True,'observer_binder':False}
if __name__=='__main__':print(json.dumps(verify(*sys.argv[1:]),indent=2,sort_keys=True))
