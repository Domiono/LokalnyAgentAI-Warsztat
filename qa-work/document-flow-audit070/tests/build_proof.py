"""Actual local SDK, exact audited source kind, scratch ephemeral app signatures only."""
import hashlib,io,json,sys,zipfile,subprocess,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
import document_program070 as doc,document_graph070 as g
def tamper_build(built,mutator):
 out=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(built)) as z,zipfile.ZipFile(out,'w') as w:
  for n in z.namelist():w.writestr(n,mutator(n,z.read(n)))
 return out.getvalue()
def main():
 files=sorted(f for f in (ROOT/'artifacts').glob('app*-source.zip') if re.fullmatch(r'app[0-9]+-source\.zip',f.name))
 assert [f.name for f in files]==[f'app{i}-source.zip' for i in range(1,6)]
 for file in files:
  raw=file.read_bytes();assert doc.source_goal(raw) is not None
  output=file.with_name(file.name.replace('-source','-built'))
  built=output.read_bytes() if output.exists() and "--fresh" not in sys.argv else doc.build_archive(raw)
  verified=doc.inspect_built(built,raw);assert verified
  apk,proof=verified;output.write_bytes(built)
  assert not proof['installed'] and not proof['device_tested'] and proof['permissions']==[]
  # Recompute structural proof with altered manifest metadata in outer ZIP;
  # independent package+source+signature check still rejects.
  changed=tamper_build(built,lambda n,b:b+b'evil' if n.endswith('.apk') else b)
  assert doc.inspect_built(changed,raw) is None
  print(f"PASS {file.name} exact source {g.sha(raw)} signed APK {g.sha(apk)} ({len(apk)} bytes), package {proof['package']}, permissions 0, signature/alignment verified; installed=False/device_tested=False",flush=True)
 # New allowlist must not support arbitrary source or unverified kind.
 from unittest.mock import patch
 from app_build069 import build_verified
 from docx_program069 import toolchain
 tc=toolchain();assert tc is not None
 with patch('subprocess.run',side_effect=AssertionError('invalid source must never reach compiler')):
  try:build_verified(b'corrupted',doc.NAMES,'pl.bob.document.f123456789abc',doc.KIND,doc.STEM,tc)
  except ValueError:pass
  else:raise AssertionError('unsafe arbitrary source accepted')
 print('PASS corrupted source held before any compiler call',flush=True)
if __name__=='__main__':main()
