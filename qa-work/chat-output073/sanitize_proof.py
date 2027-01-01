"""Exact bounded synthetic evidence; exclude screenshots, binaries, full logs, auth and model bytes."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
required={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','gated-ui.log','gated-crash.log','gated-java-compile.log','gated-qa-overlay.sha256','gated-apk.sha256','gated-host-loopback.log','native-output-independent.json'}
required|={'gated/'+n for n in ('receipts.json','calls.json','transport-errors.json','last-state.json','lifecycle.log','retry-progress.xml','same-owner-return.xml','cancel-child-reaped.xml','direct-result.xml','retry-result.xml','room-result.xml','limit-result.xml','hidden-result.xml','writing-result.xml','cancel-result.xml')}
optional={'geometry-assets.log','gated-build.log','emulator.log','gated/last-ui.xml','gated/am-start.txt'}
if (src/'status.txt').exists():assert all((src/p).is_file() for p in required),'essential proof missing'
total=0
for name in sorted(required|optional):
 p=src/name
 if not p.is_file() or p.is_symlink():continue
 b=p.read_bytes();assert len(b)<=256*1024;b.decode('utf-8-sig',errors='strict')
 for env in ('RUNNER_TEMP','GITHUB_WORKSPACE'):
  if os.environ.get(env):b=b.replace(os.environ[env].encode(),b'<runner>')
 assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b and b'Bearer qa-output073' not in b
 total+=len(b);assert total<=512*1024
 out=dst/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
