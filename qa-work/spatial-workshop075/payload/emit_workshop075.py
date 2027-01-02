from pathlib import Path
import json,hashlib,base64,sys
r=Path(sys.argv[1]);job=sys.argv[2];sha=lambda b:hashlib.sha256(b).hexdigest()
need={'source.txt','exact-overlay.txt','status.txt','ui-result.log','geometry-export-proof.json'}
if job=='geometry-android':need|={'spatial-workshop-host-stream.json','spatial-workshop-default-off.xml','spatial-workshop-preview.xml','spatial-workshop-saved.xml','spatial-workshop-disabled.xml','android-runtime.log'}
files=[];total=0
for p in sorted(r.rglob('*'),key=lambda p:(p.name not in need,str(p))):
 if not p.is_file() or p.is_symlink():continue
 n=p.relative_to(r).as_posix();b=p.read_bytes();assert len(b)<=8*1024*1024
 inc=p.suffix in ('.txt','.log','.json','.xml') and len(b)<=256*1024 and total+len(b)<=800*1024
 files.append({'path':n,'sha256':sha(b),'bytes':len(b),'included':inc})
 if inc:
  b.decode('utf-8-sig',errors='strict');assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b
  total+=len(b);print('BOB075_WORKSHOP_PROOF',n,sha(b),len(b));s=base64.b64encode(b).decode();[print(s[i:i+96])for i in range(0,len(s),96)];print('BOB075_WORKSHOP_END',n)
b=json.dumps(files,separators=(',',':'),ensure_ascii=False).encode();print('BOB075_WORKSHOP_MANIFEST',sha(b),base64.b64encode(b).decode())
if (r/'status.txt').exists():assert need<={x['path'] for x in files if x['included']}
