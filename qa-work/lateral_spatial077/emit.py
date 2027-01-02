"""Bounded synthetic proof only. No uploaded APK, GLB or image payload."""
import base64,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);names=('source-proof.json', 'sdk-pins.txt', 'geometry-assets.log', 'apk-proof.txt', 'ui-result.log', 'lateral-host-stream.json', 'lateral-glb-audit.json', 'verified-native.json', 'lateral-saved.glb', 'lateral-default-off.xml', 'lateral-gap-held.xml', 'lateral-typed.xml', 'lateral-reviewed.xml', 'lateral-initial-preview.xml', 'lateral-revision-reviewed.xml', 'lateral-revised-preview.xml', 'lateral-saved.xml', 'lateral-disabled.xml', 'lateral-first-failure.xml', 'cleanup.txt', 'status.txt')
rows=[]
for n in names:
 f=p/n
 if f.is_file() and not f.is_symlink():
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest();included=len(b)<=100000;rows.append({'name':n,'bytes':len(b),'sha256':h,'included':included})
  if included:print('BOB077_PROOF',n,h,len(b));print(base64.b64encode(b).decode())
  else:print('BOB077_OMITTED_OVERSIZE',n,h,len(b))
print('BOB077_MANIFEST',json.dumps(rows,sort_keys=True))
