"""Only exact bounded synthetic proof; no raw model/sample files, APK, screenshots."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
root={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','gated-ui.log','gated-lifecycle-final.log','gated-crash.log','gated-java-compile.log','gated-qa-overlay.sha256','gated-apk.sha256','gated-import-adapter.log','native-import-independent.json'}
required={'import072-last-trace.log','import072-last-state.json','import072-first-trace.log','import072-copy-crash-trace.log','import072-before.json','import072-selected.json','import072-child-proof.json','import072-crash-copy.json','import072-crash-stage.json','import072-invalid-held.xml','import072-copy-cancelled.xml','import072-health-held.xml','import072-selected.xml','import072-crash-copy-held.xml','import072-crash-stage-held.xml'}
paths=root|{'gated/'+n for n in required};optional={'geometry-assets.log','gated-build.log','emulator.log','gated/last-ui.xml','gated/am-start.txt'}
if (src/'status.txt').is_file():assert all((src/p).is_file() for p in paths),'essential proof missing'
total=0
for name in sorted(paths|optional):
 p=src/name
 if not p.is_file() or p.is_symlink():continue
 b=p.read_bytes();assert len(b)<=256*1024;b.decode('utf-8-sig',errors='strict')
 for env in ('RUNNER_TEMP','GITHUB_WORKSPACE'):
  if os.environ.get(env):b=b.replace(os.environ[env].encode(),b'<runner>')
 assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b
 total+=len(b);assert total<=512*1024
 out=dst/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
