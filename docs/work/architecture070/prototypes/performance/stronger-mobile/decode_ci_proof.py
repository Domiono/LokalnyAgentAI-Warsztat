"""Decode exact bounded text records from completed GitHub Actions job log. No network."""
import re,sys,base64,hashlib
from pathlib import Path
src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=False)
allowed={'preregister.sha256','runner-preflight.json','native-preflight.json','ci-acquisition.log','ci-run.log','resource-result.json','resource-supervision.json','plan-partial.json','plan-result.json','plan-supervision.json','resource-diagnostics.txt','plan-diagnostics.txt','result-manifest.sha256','not-staged.txt'}
ts=re.compile(r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z\s?')
head=re.compile(r'^([a-z0-9._-]+) sha256=([0-9a-f]{64}) bytes=(\d+)$')
chars=re.compile(r'^[A-Za-z0-9+/=]+$')
lines=[ts.sub('',l).strip() for l in src.read_text(errors='replace').splitlines()]
files={}
for i,line in enumerate(lines):
 m=head.fullmatch(line)
 if not m:continue
 name,expected,size=m[1],m[2],int(m[3])
 assert name in allowed and name not in files and size<=512*1024
 length=(size+2)//3*4;encoded=''
 for fragment in lines[i+1:]:
  if len(encoded)==length:break
  assert chars.fullmatch(fragment) and len(fragment)<=96
  encoded+=fragment;assert len(encoded)<=length
 assert len(encoded)==length
 b=base64.b64decode(encoded,validate=True)
 assert len(b)==size and hashlib.sha256(b).hexdigest()==expected
 b.decode('utf-8');files[name]=b
assert files and sum(map(len,files.values()))<=512*1024
# A not-staged single-file blocker intentionally has no execution manifest.
if set(files)!={'not-staged.txt'}:
 manifest=files['result-manifest.sha256'].decode()
 expected={n.removeprefix('./'):h for line in manifest.splitlines() if line for h,n in [line.split(maxsplit=1)]}
 assert set(expected)==set(files)-{'result-manifest.sha256'}
 assert all(hashlib.sha256(files[n]).hexdigest()==h for n,h in expected.items())
for n,b in files.items():(out/n).write_bytes(b)
print('Verified exact text files:',', '.join(sorted(files)))
