"""Bound selected synthetic native proof, omit screenshots and unrelated logs."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
root={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','gated-ui.log','gated-lifecycle-final.log','gated-crash.log','gated-java-compile.log','gated-qa-overlay.sha256','gated-apk.sha256','gated-setup-jvm.log','native-setup-independent.json'}
required={'setup072-trace.log','setup072-state.json','setup072-process-proof.json','setup072-background-owner.json','setup072-trim-command.txt','setup072-idle-proof.json','setup072-explicit-stop.xml','setup072-profile-rollback.xml','setup072-background-stop.xml','setup072-fresh-ready.xml','setup072-idle-release.xml'}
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
