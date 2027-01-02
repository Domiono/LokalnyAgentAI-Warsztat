"""Bounded synthetic logs only. Never upload APK, model, image or raw GLB."""
import base64,hashlib,json,sys
from pathlib import Path
R=Path(sys.argv[1]);assert R.is_dir();sha=lambda b:hashlib.sha256(b).hexdigest()
priority=['source.txt', 'source-parent.txt', 'source-proof.txt', 'exact-current-source.txt', 'status.txt', 'ui-result.log', 'inline074-product-cases.json', 'inline074-product-host-trace.json', 'inline-receipt.json', 'inline074-input-trace.json', 'inline074-product-first-failure.xml', 'inline074-default-off.xml', 'inline074-positive-reviewed.xml', 'inline074-positive-preview.xml', 'inline074-wrong-reviewed.xml', 'inline074-negative-held.xml', 'inline074-expiry-reviewed.xml', 'inline074-draft-preserved.xml', 'inline074-expired-held.xml', 'inline074-cancel-reviewed.xml', 'inline074-cancel-preview.xml', 'inline074-project-changed.xml', 'inline074-restart-held.xml', 'inline-name-spelling-popup.xml', 'inline-saved.xml', 'android-runtime.log', 'qa-apk-proof.txt', 'qa-certificate-proof.txt', 'geometry-assets.log', 'geometry-apk-assets.txt', 'pinned-qa-dependency.txt', 'qa-injections.txt', 'regression-summary.txt', 'build.txt', 'emulator.log', 'crash.log']
entries=[];total=0;included=set()
for p in sorted(R.rglob('*'),key=lambda p:(priority.index(p.name) if p.name in priority else len(priority),str(p))):
 if not p.is_file() or p.is_symlink():continue
 n=p.relative_to(R).as_posix();assert p.stat().st_size<=8*1024*1024
 b=p.read_bytes();h=sha(b);ok=p.name in priority and len(b)<=256*1024 and total+len(b)<=768*1024
 entries.append({'path':n,'sha256':h,'bytes':len(b),'included':ok})
 if ok:
  b.decode('utf-8-sig',errors='strict');assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b
  total+=len(b);included.add(n);print('BOB074_GEOMETRY_PRODUCT_PROOF',n,h,len(b))
  e=base64.b64encode(b).decode();[print(e[i:i+96]) for i in range(0,len(e),96)];print('BOB074_GEOMETRY_PRODUCT_END',n)
raw=json.dumps(entries,separators=(',',':'),ensure_ascii=False).encode();print('BOB074_GEOMETRY_PRODUCT_MANIFEST',sha(raw),base64.b64encode(raw).decode())
necessary={n for n in ('source.txt','source-parent.txt','source-proof.txt','exact-current-source.txt','ui-result.log','inline074-product-cases.json','inline074-product-host-trace.json','inline-receipt.json','inline074-input-trace.json','inline074-product-first-failure.xml','android-runtime.log','status.txt') if (R/n).is_file()}
assert necessary<=included,('product evidence not included',sorted(necessary-included))
if (R/'status.txt').exists():
 assert {'source.txt','source-parent.txt','source-proof.txt','status.txt','inline074-product-cases.json','inline074-product-host-trace.json','inline-receipt.json','inline074-input-trace.json','inline074-positive-reviewed.xml','inline074-positive-preview.xml','inline074-negative-held.xml','inline074-draft-preserved.xml','inline074-expired-held.xml','inline074-cancel-preview.xml','inline074-project-changed.xml','inline074-restart-held.xml','inline-saved.xml','android-runtime.log'}<=included
 cases=json.loads((R/'inline074-product-cases.json').read_text())
 assert len(cases)==10 and len({c['case'] for c in cases})==10
