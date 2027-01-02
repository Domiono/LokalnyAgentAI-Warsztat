"""Existing actual setup/cancel/background/idle gate on final source."""
import os,subprocess,sys,tempfile,shutil
from pathlib import Path
from android_controls import adb
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
qa=Path(__file__).parent.resolve();root=qa/'setup072'
env={**os.environ,'BOB_READ_FOREGROUND071_MODE':'gated','PYTHONPATH':os.pathsep.join(map(str,(qa,root)))}
subprocess.run([sys.executable,str(root/'android_setup072.py')],env=env,check=True,timeout=550)
with tempfile.TemporaryDirectory(prefix='bob072-setup-proof-') as name:
 d=Path(name);g=d/'gated';g.mkdir()
 for n in ('setup072-process-proof.json','setup072-idle-proof.json','setup072-background-owner.json','setup072-trace.log','setup072-state.json'):
  shutil.copyfile(Path('result')/n,g/n)
 subprocess.run([sys.executable,str(root/'verify_setup072.py'),str(d)],check=True)
