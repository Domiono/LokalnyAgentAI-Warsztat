"""Actual JVM version of native provider + Python exact plan/receipt parity."""
import os,tempfile,subprocess,json
from pathlib import Path
from fixtures070 import setup,state,READ,CRIT
import providers070,controller070
from auth070 import Auth
def main():
 with tempfile.TemporaryDirectory() as d:
  r=Path(d)/'project';r.mkdir();orig=setup(r)
  cp=os.environ['BOB_NATIVE_TEST_CP']
  assert cp and all(Path(x).exists() for x in cp.split(os.pathsep)),'explicit compiled app/fixture classpath required'
  j=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestNativeReadPilot070',str(r),str(Path(d)/'store')],capture_output=True,text=True)
  assert j.returncode==0,j.stderr
  raw={x.split(' ',1)[0]:json.loads(x.split(' ',1)[1]) for x in j.stdout.splitlines() if x.startswith(('PLAN ','RESULT '))}
  st,mem=state(r)
  try:
   p,reg=providers070.prepare(st.chat,READ,CRIT);assert p==raw['PLAN'],(p,raw['PLAN'])
   result=controller070.run(p,reg,controller070.Store(st.chat,Auth(os.urandom(32))),expected=p)
   assert result==raw['RESULT'],[(x,y) for x,y in zip(result['steps'],raw['RESULT']['steps']) if x!=y]
  finally:mem.db.close()
  assert {x.name:x.read_bytes() for x in r.iterdir()}==orig
  print('PASS exact Java/Python provider plan+full verified receipt equality, native JVM pause/resume, original bytes unchanged',flush=True)
if __name__=='__main__':main()
