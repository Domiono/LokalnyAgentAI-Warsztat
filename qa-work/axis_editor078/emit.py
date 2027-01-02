"""Bounded synthetic proof only. No uploaded APK, GLB or image payload."""
import base64,hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1]);names=('source-proof.json', 'sdk-pins.txt', 'geometry-assets.log', 'apk-proof.txt', 'qa-version.txt', 'crash-proof.txt', 'ui-result.log', 'axis-host-stream.json', 'axis-glb-audit.json', 'verified-native.json', 'axis-saved.glb', 'axis-default-off.xml', 'axis-x-blank.xml', 'axis-y-blank.xml', 'axis-y-reopened.xml', 'axis-gap-held.xml', 'axis-y-hole-locked.xml', 'axis-contact-retained.xml', 'axis-reviewed.xml', 'axis-initial-preview.xml', 'axis-revision-reviewed.xml', 'axis-revised-preview.xml', 'axis-saved.xml', 'axis-picker.xml', 'axis-disabled.xml', 'axis-first-failure.xml', 'cleanup.txt', 'status.txt')
rows=[]
for n in names:
 f=p/n
 if f.is_file() and not f.is_symlink():
  b=f.read_bytes();h=hashlib.sha256(b).hexdigest();included=len(b)<=100000;rows.append({'name':n,'bytes':len(b),'sha256':h,'included':included})
  if included:print('BOB078_PROOF',n,h,len(b));print(base64.b64encode(b).decode())
  else:print('BOB078_OMITTED_OVERSIZE',n,h,len(b))
print('BOB078_MANIFEST',json.dumps(rows,sort_keys=True))
