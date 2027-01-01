"""Exact bounded synthetic evidence; omit raw images and unrelated logs."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
root={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','gated-ui.log','gated-lifecycle-final.log','gated-crash.log','gated-java-compile.log','gated-native-java-parity.log','gated-resume-receipt.log','gated-qa-overlay.sha256','gated-apk.sha256','gated-foreground-jvm.log'}
required={'foreground072-cancel-before.json','foreground072-cancel-paused.json','foreground072-cancel-final.json','foreground072-cancel-trace.log','foreground072-cancel-history.json','foreground072-queue-before.json','foreground072-queue-held-history.json','foreground072-queue-held-trace.log','foreground072-queue-owner.json','foreground072-trace-final.log','foreground072-history-final.json','foreground072-held-draft.xml','foreground072-fresh-send.xml'}
paths=root|{'gated/'+n for n in required}; optional={'geometry-assets.log','jvm-fixture-hashes.txt','gated-build.log','emulator.log','gated/last-ui.xml','gated/grounded-errors.log'}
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
