"""Only bounded synthetic proof members; no raw host logs, keys, APK, GLB or image upload."""
import hashlib,json,base64,sys
from pathlib import Path
p=Path(sys.argv[1]);assert p.is_dir() and not p.is_symlink();names=('source-proof.json','sdk-pins.txt','geometry-assets.log','apk-proof.txt','qa-version.txt','runner-proof.json','first-failure.json','context079-host-stream.json','context079-off.xml','context079-one.xml','context079-two.xml','context079-default-fields.xml','context079-retired.xml','context079-first-failure.xml','crash-proof.txt','cleanup.txt','status.txt','system-browser.json','node-distribution.txt','context-proof.json','native-reaped.json')
rows=[];total=0
for n in names:
 f=p/n
 if not f.exists() and not f.is_symlink():continue
 assert f.is_file() and not f.is_symlink();b=f.read_bytes();digest=hashlib.sha256(b).hexdigest();included=len(b)<=90000 and total+len(b)<=300000;rows.append({'name':n,'sha256':digest,'bytes':len(b),'included':included})
 if included:total+=len(b);print('BOB079_CONTEXT_PROOF',n,digest,len(b));print(base64.b64encode(b).decode())
 else:print('BOB079_CONTEXT_OMITTED',n,digest,len(b))
print('BOB079_CONTEXT_MANIFEST',json.dumps(rows,sort_keys=True))
