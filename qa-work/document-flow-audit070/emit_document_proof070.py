"""Standard public CI proof via logs only: no Actions artifact/cache storage."""
import base64, hashlib, json
from pathlib import Path
from sys import argv
root=Path(argv[1]);job=argv[2]
assert root.is_dir() and job in {'flow-windows','flow-android'}
entries=[];payloads=[];total=0
for f in sorted(root.rglob('*')):
 if not f.is_file() or f.is_symlink():continue
 name=f.relative_to(root).as_posix()
 assert all(part not in {'','.','..'} for part in name.split('/'))
 if f.suffix.lower() not in {'.txt','.log','.json','.xml','.sha256','.png'}:continue
 if len(entries)>=180:raise ValueError('proof entry cap')
 b=f.read_bytes();assert len(b)<=8*1024*1024
 h=hashlib.sha256(b).hexdigest()
 text=f.suffix.lower()!='.png' and len(b)<=256*1024 and total+len(b)<=512*1024
 if text:
  # Only synthetic result files are permitted; do not emit secrets or full
  # executable binaries under a misleading extension.
  b.decode('utf-8-sig',errors='strict')
  assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b and b'-----BEGIN RSA PRIVATE KEY-----' not in b
  total+=len(b);payloads.append((name,h,b))
 entries.append({'name':name,'sha256':h,'bytes':len(b),'included':text})
for name,h,b in payloads:
 print('BOB070_PROOF',job,name,h,len(b))
 enc=base64.b64encode(b).decode('ascii')
 for i in range(0,len(enc),96):print(enc[i:i+96])
 print('BOB070_END',name)
m=json.dumps({'job':job,'entries':entries},ensure_ascii=False,separators=(',',':')).encode('utf-8')
print('BOB070_MANIFEST',hashlib.sha256(m).hexdigest(),base64.b64encode(m).decode('ascii'))
assert entries and any(x['name']=='source.txt' and x['included'] for x in entries)
