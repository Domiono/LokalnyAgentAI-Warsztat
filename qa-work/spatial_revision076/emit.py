"""Bounded synthetic proof only. No uploaded APK, GLB or image payload."""
import base64,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);names=('source-proof.json','sdk-pins.txt','geometry-assets.log','managed-jvm.log','managed-audit.json','apk-proof.txt','ui-result.log','native-proof.json','native-partial.json','worker-events.txt','first-failure.xml','cleanup.txt','status.txt')
rows=[]
for n in names:
 f=p/n
 if f.is_file() and not f.is_symlink():
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest();included=len(b)<=100000;rows.append({'name':n,'bytes':len(b),'sha256':h,'included':included})
  if included:print('BOB076_PROOF',n,h,len(b));print(base64.b64encode(b).decode())
  else:print('BOB076_OMITTED_OVERSIZE',n,h,len(b))
print('BOB076_MANIFEST',json.dumps(rows,sort_keys=True))
