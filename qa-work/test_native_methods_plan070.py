"""Actual JVM native binder heldout fixture; no native Keystore/SQLite claim."""
import os,tempfile,subprocess
from pathlib import Path
from test_native_methods_windows070 import seed
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'data';p.mkdir();old=seed(p);cp=os.environ['BOB_METHOD070_TEST_CP']
 r=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestNativeMethodsPlan070',str(p),str(Path(d)/'store')],capture_output=True,text=True,timeout=30)
 assert r.returncode==0,(r.stdout,r.stderr)
 print(r.stdout,end='')
 assert {x.name:x.read_bytes() for x in p.iterdir()}==old
