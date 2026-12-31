"""Run compiled actual native provider/runner against untouched Wav/Png/Csv fixtures."""
import os,tempfile,subprocess
from pathlib import Path
from fixtures070 import setup
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/'data';root.mkdir();originals=setup(root);cp=os.environ['BOB_NATIVE_TEST_CP']
 r=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestPausedReceipt070',str(root),str(Path(d)/'store')],capture_output=True,text=True)
 print(r.stdout,end='');assert r.returncode==0,r.stderr
 assert {x.name:x.read_bytes() for x in root.iterdir()}==originals
 print('PASS actual original source bytes unchanged')
