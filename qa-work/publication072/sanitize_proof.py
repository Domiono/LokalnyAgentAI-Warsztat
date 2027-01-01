"""Exact bounded synthetic evidence, no raw personal data or screenshots."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
root={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','gated-ui.log','gated-lifecycle-final.log','gated-crash.log','gated-java-compile.log','gated-qa-overlay.sha256','gated-apk.sha256','gated-publication-parity.log','native-publication-independent.json'}
required={'publication072-delete-before.json','publication072-delete-held.json','publication072-delete-held.log','publication072-delete-held-history.json','publication072-delete-resume.log','publication072-delete-resumed.json','publication072-delete-resumed-history.json','publication072-rebound-before.json','publication072-rebound-held.json','publication072-rebound-held.log','publication072-rebound-held-history.json','publication072-rebound-resume.log','publication072-rebound-resumed.json','publication072-rebound-resumed-history.json','publication072-queue-before.json','publication072-queue-owner.json','publication072-queue-held.log','publication072-queue-held-history.json','publication072-queue-fresh-history.json','publication072-last-trace.log','publication072-last-history.json'}
required|={'publication072-'+case+'-'+kind+'.xml' for case,kind in [('delete','held'),('delete','resumed'),('rebound','held'),('rebound','resumed'),('queue','held'),('queue','fresh')]}
paths=root|{'gated/'+n for n in required};optional={'geometry-assets.log','jvm-fixture-hashes.txt','gated-build.log','emulator.log','gated/last-ui.xml','gated/grounded-errors.log'}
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
