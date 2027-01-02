"""Bounded synthetic native proof only; no APK, GLB, images, user or model data upload."""
from pathlib import Path
import hashlib,base64,json,sys
r=Path(sys.argv[1]);sha=lambda b:hashlib.sha256(b).hexdigest();files=[];total=0
priority=['source.txt','source-parent.txt','source-proof.txt','exact-current-source.txt','build.txt','geometry-assets.log','qa-apk-proof.txt','qa-certificate-proof.txt','ui-result.log','spatial075-native-proof.json','status.txt','android-runtime.log','crash.log']
for p in sorted(r.rglob('*'),key=lambda p:(priority.index(p.name) if p.name in priority else len(priority),str(p))):
 if not p.is_file() or p.is_symlink():continue
 n=p.relative_to(r).as_posix();b=p.read_bytes();include=(p.name in priority or p.name.startswith('spatial-') and p.suffix=='.xml' or p.name=='last-ui.xml') and len(b)<=256*1024 and total+len(b)<=512*1024;files.append({'path':n,'sha256':sha(b),'bytes':len(b),'included':include})
 if include:
  b.decode('utf-8-sig',errors='strict');assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b;total+=len(b);print('BOB075_SPATIAL_PROOF',n,sha(b),len(b));e=base64.b64encode(b).decode();[print(e[i:i+96])for i in range(0,len(e),96)];print('BOB075_SPATIAL_END',n)
b=json.dumps(files,separators=(',',':'),ensure_ascii=False).encode();print('BOB075_SPATIAL_MANIFEST',sha(b),base64.b64encode(b).decode())
if (r/'status.txt').exists():
 included={x['path'] for x in files if x['included']};assert {'source.txt','source-parent.txt','source-proof.txt','exact-current-source.txt','ui-result.log','spatial075-native-proof.json','status.txt','spatial-legacy-default-off.xml','spatial-qa-default-off.xml','spatial-positive-preview.xml','spatial-saved.xml','spatial-saf-returned.xml','spatial-wrong-held.xml','android-runtime.log'}<=included
 rows=json.loads((r/'spatial075-native-proof.json').read_text());assert [x['verified'] for x in rows if x['kind']=='actual_receipt']==[True,True,True,True,False] and len([x for x in rows if x['kind']=='actual_saf_saved'])==len([x for x in rows if x['kind']=='actual_saf_cancelled'])==1 and not any(x['kind']=='failure' for x in rows)
