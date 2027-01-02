"""Final exact native pin+memory UI fixture wrapper, local synthetic reads only."""
import os,subprocess,sys,time,json
from pathlib import Path
from android_controls import adb
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
root=Path(__file__).parent.resolve();trace=Path('result/pin072-http-trace.txt').resolve();server=Path('result/pin072-server.log').resolve()
with server.open('w') as log:
 p=subprocess.Popen([sys.executable,str(root/'browser-pin072/pin_fixture072.py'),str(trace)],stdout=log,stderr=subprocess.STDOUT)
 try:
  for i in range(50):
   if server.read_text().startswith('READY '):break
   time.sleep(.1)
  assert server.read_text().startswith('READY ') and p.poll() is None
  adb('reverse','tcp:18712','tcp:18712')
  env={**os.environ,'PYTHONPATH':os.pathsep.join(map(str,(root,root/'browser-pin072')))}
  subprocess.run([sys.executable,str(root/'browser-pin072/android_pin_ui072.py'),str(trace)],env=env,check=True)
  a=['docs.example.org','/manual/guide.html'];b=['docs.example.org','/manual/reference.html'];c=['other.example.org','/guide.html']
  assert [json.loads(x) for x in trace.read_text().splitlines()]==[a,b,c,a]
  print('ACTUAL_NATIVE_TRACE='+json.dumps([json.loads(x) for x in trace.read_text().splitlines()]),flush=True)
  print('PASS final native pin+memory exactly four synthetic GET')
 finally:
  adb('reverse','--remove','tcp:18712');p.terminate();p.wait(timeout=10)
