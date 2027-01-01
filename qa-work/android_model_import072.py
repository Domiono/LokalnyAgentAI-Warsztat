"""Existing actual SAF import gate on final source, independent exact evidence check."""
import os,subprocess,sys,tempfile,shutil
from pathlib import Path
from android_controls import adb
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
qa=Path(__file__).parent.resolve();root=qa/'model-import072'
env={**os.environ,'BOB_READ_FOREGROUND071_MODE':'gated','PYTHONPATH':os.pathsep.join(map(str,(qa,root)))}
subprocess.run([sys.executable,str(root/'android_import072.py')],env=env,check=True,timeout=900)
with tempfile.TemporaryDirectory(prefix='bob072-import-proof-') as name:
 d=Path(name);g=d/'gated';g.mkdir()
 for n in ('import072-before.json','import072-selected.json','import072-child-proof.json','import072-crash-copy.json','import072-crash-stage.json','import072-first-trace.log','import072-copy-crash-trace.log','import072-last-trace.log','import072-last-state.json'):
  shutil.copyfile(Path('result')/n,g/n)
 subprocess.run([sys.executable,str(root/'verify_import072.py'),str(d)],check=True)
