"""Final exact native scope fixture wrapper: fresh local transport, no production authority changes."""
import os,subprocess,sys,time,json
from pathlib import Path
from android_controls import adb
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
root=Path(__file__).parent.resolve();trace=Path('result/scope072-http-trace.txt').resolve();server=Path('result/scope072-server.log').resolve()
with server.open('w') as log:
 p=subprocess.Popen([sys.executable,str(root/'revision071/ui_revision_fixture071.py'),str(trace)],stdout=log,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if server.read_text().startswith('READY '):break
   time.sleep(.1)
  assert server.read_text().startswith('READY ') and p.poll() is None
  adb('reverse','tcp:18711','tcp:18711')
  env={**os.environ,'PYTHONPATH':os.pathsep.join(map(str,(root,root/'revision071',root/'browser-scope072')))}
  proc=subprocess.run([sys.executable,str(root/'browser-scope072/android_scope072_ui.py'),str(trace)],env=env,check=True)
  assert [json.loads(x) for x in trace.read_text().splitlines()]==[['talver.example.org','/manual']]*2
  print('ACTUAL_NATIVE_TRACE='+json.dumps([json.loads(x) for x in trace.read_text().splitlines()]),flush=True)
  print('PASS final native scope exactly two synthetic GET')
 finally:
  adb('reverse','--remove','tcp:18711');p.terminate();p.wait(timeout=10)
