"""Bounded synthetic native proof: no APK, PNG, raw model/file, token or private data upload."""
import base64,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);sha=lambda b:hashlib.sha256(b).hexdigest()
names={'source.txt','source-parent.txt','source-proof.json','status.txt','ui-result.log','aspect074-cases.json','aspect074-negative.json','art-square.log','art-square-proof.json','build.txt','qa-apk-proof.txt','qa-certificate-proof.txt','android-runtime.log','crash.log','emulator.log','aspect074-first-failure.xml','aspect074-picker-first-failure.xml','aspect074-picker-proof.json','aspect074-post-cleanup-only.xml','aspect074-square-options.xml','aspect074-alpha-held.xml'}
entries=[];included=set();total=0
for f in sorted(p.rglob('*')):
 if not f.is_file() or f.is_symlink():continue
 n=f.relative_to(p).as_posix();b=f.read_bytes();assert len(b)<=8*1024*1024
 keep=(f.name in names or (f.name.startswith('aspect074-confirm-') and f.suffix=='.xml')or(f.name.startswith('aspect074-complete-')and f.suffix=='.xml')or(f.name.startswith('aspect074-picker-selected-')and f.suffix=='.xml'))and len(b)<=256*1024 and total+len(b)<=768*1024
 entries.append(dict(path=n,sha256=sha(b),bytes=len(b),included=keep))
 if keep:
  b.decode('utf-8-sig',errors='strict');assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b
  total+=len(b);included.add(n);print('BOB074_ASPECT_PROOF',n,sha(b),len(b))
  enc=base64.b64encode(b).decode();[print(enc[i:i+96])for i in range(0,len(enc),96)];print('BOB074_ASPECT_END',n)
raw=json.dumps(entries,separators=(',',':'),ensure_ascii=False).encode();print('BOB074_ASPECT_MANIFEST',sha(raw),base64.b64encode(raw).decode())
if (p/'status.txt').exists():
 assert {'source.txt','source-parent.txt','source-proof.json','status.txt','ui-result.log','aspect074-cases.json'}<=included
 cases=json.loads((p/'aspect074-cases.json').read_text());assert len(cases)==7
 if (p/'art-square-proof.json').exists():assert {'art-square-proof.json','art-square.log','android-runtime.log','aspect074-square-options.xml','aspect074-alpha-held.xml','aspect074-picker-proof.json'}<=included
 else:assert 'aspect074-negative.json' in included
if (p/'aspect074-picker-proof.json').is_file():assert 'aspect074-picker-proof.json' in included
