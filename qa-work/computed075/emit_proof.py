"""Bounded synthetic evidence only; no binary, keys, private files or payload upload."""
import base64,hashlib,json,os,sys
from pathlib import Path
r=Path(sys.argv[1]);sha=lambda b:hashlib.sha256(b).hexdigest();rows=[];total=0
required={'source.txt','binding.txt','overlay-hashes.txt','sdk-pins.txt','host-proof.json','host-build-exit.txt','native-proof.json','native-test-exit.txt','api.txt','abi.txt','android-runtime.log','cleanup-host.log','status.txt','app2-ui.xml','export-progress.json','picker-last.xml','input-progress.json','source-map-proof.json'};optional={'last-ui.xml','export-progress.json','picker-last.xml','input-progress.json','emulator.log','cleanup-hold.txt','sdk-setup-exit.txt','prelaunch-cleanup.txt','host-build.log','native-test.log','device.txt'}
for n in sorted(required|optional):
 p=r/n
 if not p.exists():continue
 assert p.is_file() and not p.is_symlink() and p.stat().st_size<=128*1024;b=p.read_bytes();b.decode('utf-8-sig',errors='strict')
 for k in ('RUNNER_TEMP','GITHUB_WORKSPACE','ANDROID_HOME'):
  if os.environ.get(k):b=b.replace(os.environ[k].encode(),b'<runner>')
 assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b and b'BOB_COMPUTED_QA_PASS=' not in b
 total+=len(b);assert total<=384*1024;rows.append({'name':n,'sha256':sha(b),'bytes':len(b),'included':True});print('BOB075_COMPUTED_R3_PROOF',n,sha(b),len(b))
 s=base64.b64encode(b).decode()
 for i in range(0,len(s),96):print(s[i:i+96])
 print('BOB075_COMPUTED_R3_END',n)
m=json.dumps({'job':'computed-record075-blind-app2-x86-R3','entries':rows},sort_keys=True,separators=(',',':')).encode();print('BOB075_COMPUTED_R3_MANIFEST',sha(m),base64.b64encode(m).decode());assert any(x['name']=='source.txt' for x in rows)
if (r/'status.txt').is_file():assert required<={x['name'] for x in rows}
