"""Bound exact synthetic proof; retain PNG hashes only via existing emitter."""
import os,sys
from pathlib import Path
src,dst=map(Path,sys.argv[1:]);assert src.is_dir() and not dst.exists();dst.mkdir()
terms=[(os.environ.get('RUNNER_TEMP'),'<runner-temp>'),(os.environ.get('GITHUB_WORKSPACE'),'<checkout>')]
# All essential actual receipts and traces must fit the existing 512 KiB text emitter;
# do not silently omit proof on a nominal passing run.
required={'source.txt','exact-source.txt','overlay-hashes.txt','api.txt','abi.txt','status.txt','independent-native-comparison.json','gated-foreground-jvm.log'}
for mode in ('baseline','gated'):
 required.update({mode+'-ui.log',mode+'-lifecycle-final.log',mode+'-crash.log',mode+'-java-compile.log',mode+'-native-java-parity.log',mode+'-resume-receipt.log',mode+'-qa-overlay.sha256',mode+'-apk.sha256'})
 for n in ('before-envelope.json','final-envelope.json','reopened-envelope.json','lifecycle-proof.json','lifecycle.log','completed-trace.log','reopened-trace.log','result-history.json'):
  required.add(mode+'/read-foreground071-'+n)
required.add('gated/read-foreground071-paused-envelope.json')
required.update({'gated/read-foreground071-paused.xml','baseline/pilot070-result.xml','gated/pilot070-result.xml'})
optional={'geometry-assets.log','jvm-fixture-hashes.txt','baseline-build.log','gated-build.log','emulator.log'}
for mode in ('baseline','gated'):
 optional.update({mode+'/last-ui.xml',mode+'/grounded-errors.log',mode+'/launcher-anr.xml',mode+'/qa-shade-recovered.xml',mode+'/pilot070-preview.xml'})
success=(src/'status.txt').is_file()
if success:assert all((src/p).is_file() for p in required),'essential proof missing'
total=0
for name in sorted(required|optional):
 f=src/name
 if not f.is_file() or f.is_symlink():continue
 b=f.read_bytes();assert len(b)<=256*1024
 b.decode('utf-8-sig',errors='strict')
 for key,val in terms:
  if key:b=b.replace(key.encode(),val.encode())
 assert b'-----BEGIN PRIVATE KEY-----' not in b and b'github_pat_' not in b
 total+=len(b);assert total<=512*1024,'exact required proof cap exceeded'
 out=dst/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(b)
# Images are not emitted as payload by the existing proof emitter, only SHA metadata.
for mode in ('baseline','gated'):
 for n in ('read-foreground071-paused.png','pilot070-result.png','pilot070-preview.png','last-screen.png'):
  f=src/mode/n
  if f.is_file() and not f.is_symlink():
   b=f.read_bytes();assert len(b)<=8*1024**2
   p=dst/mode/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
