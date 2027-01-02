"""Bounded synthetic text receipts only (even on failure). No binary upload."""
import base64,hashlib,json,os,sys
from pathlib import Path
root=Path(sys.argv[1]);assert root.is_dir()
sha=lambda b:hashlib.sha256(b).hexdigest()
required={'ecj-pins.txt','ecj-issuer.txt','source.txt','binding.txt','overlay-hashes.txt','sdk-pins.txt','host-proof.json','host-build.log','api.txt','abi.txt','native-proof.json','native-test.log','android-runtime.log','cleanup-host.log','status.txt'}
optional={'emulator.log','device.txt','host-build-exit.txt','native-test-exit.txt','prelaunch-cleanup.txt','cleanup-hold.txt','sdk-setup-exit.txt'}
rows=[];total=0
for name in sorted(required|optional):
 p=root/name
 if not p.exists():continue
 assert p.is_file() and not p.is_symlink() and p.stat().st_size<=128*1024
 b=p.read_bytes()
 b.decode('utf-8-sig',errors='strict')
 for env in ('RUNNER_TEMP','GITHUB_WORKSPACE','ANDROID_HOME'):
  if os.environ.get(env):b=b.replace(os.environ[env].encode(),b'<runner>')
 assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b and b'BOB_QA_EPHEMERAL_PASS=' not in b
 total+=len(b);assert total<=256*1024
 rows.append({'name':name,'sha256':sha(b),'bytes':len(b),'included':True})
 print('BOB074_ECJCORE_PROOF',name,sha(b),len(b))
 enc=base64.b64encode(b).decode('ascii')
 for i in range(0,len(enc),96):print(enc[i:i+96])
 print('BOB074_ECJCORE_END',name)
m=json.dumps({'job':'ecj-core-x86-074','entries':rows},sort_keys=True,separators=(',',':')).encode()
print('BOB074_ECJCORE_MANIFEST',sha(m),base64.b64encode(m).decode())
assert any(r['name']=='source.txt' for r in rows)
if (root/'status.txt').is_file():assert required<={r['name'] for r in rows},'incomplete success proof'
