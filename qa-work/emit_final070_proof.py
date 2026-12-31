"""Final QA only: exact synthetic file hashes and bounded actual result texts."""
import base64,hashlib,json,sys
from pathlib import Path
root=Path(sys.argv[1]);assert root.is_dir()
# Status and migration decisions first; per-case actual text next. Full
# regression transcript can exceed cap, so the exact summary is a named file
# while every raw log gets its own SHA and size (including omitted payloads).
# Keep a single base64 line below 44KiB, compatible with the existing decoder.
priority=('source.txt','source-parent.txt','source-proof.txt','version-proof.txt','exact-current-source.txt','exact-baseline-source.txt','status.txt','regression-summary.txt','migration-backend.log','migration.log','ui-result.log','qa-certificate-proof.txt','qa-apk-proof.txt','geometry-assets.log','geometry-apk-assets.txt','pinned-qa-dependency.txt','baseline-build-script-proof.txt','qa-injections.txt','jdk.txt','node.txt','ui.txt','build.txt','android-runtime.log','regression.log')
index={name:i for i,name in enumerate(priority)}
entries=[];payload=[];total=0
for p in sorted(root.rglob('*'),key=lambda p:(index.get(p.name,len(index)),p.relative_to(root).as_posix())):
 if not p.is_file() or p.is_symlink():continue
 n=p.relative_to(root).as_posix();assert all(x not in ('','.','..') for x in n.split('/'))
 size=p.stat().st_size;assert size<=128*1024*1024
 h=hashlib.sha256();count=0
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):
   count+=len(block);assert count<=size;h.update(block)
 assert count==size
 digest=h.hexdigest()
 native=n.startswith('native-runtime/') and p.suffix=='.txt'
 eligible=(p.name in index or native) and size<=32768 and total+size<=750000
 entries.append(dict(path=n,sha256=digest,bytes=size,included=eligible))
 if not eligible:continue
 raw=p.read_bytes();assert len(raw)==size and hashlib.sha256(raw).hexdigest()==digest
 raw.decode('utf-8-sig',errors='strict')
 assert b'-----BEGIN PRIVATE KEY-----' not in raw and b'github_pat_' not in raw
 total+=size;payload.append((n,digest,raw))
for n,h,raw in payload:
 print('BOB070_FINAL_PROOF',n,h,len(raw));print(base64.b64encode(raw).decode())
print('BOB070_FINAL_MANIFEST',json.dumps(entries,ensure_ascii=False,separators=(',',':')))
