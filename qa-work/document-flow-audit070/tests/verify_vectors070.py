"""Run actual generated runtime against locked exact native UI synthetic vectors."""
import os,json,base64,tempfile
from pathlib import Path
import proof
ROOT=Path(__file__).resolve().parents[1]
proof.CP=os.pathsep.join(map(str,(ROOT/'classes-portable',Path(os.environ['BOB_DOC_TEST_JSON_JAR']).resolve(strict=True))))
def decode(x):
 import hashlib
 raw=base64.b64decode(x['base64'],validate=True);assert len(raw)==x['bytes'] and hashlib.sha256(raw).hexdigest()==x['sha256'];return raw
def main():
 v=json.loads((ROOT/'TEST-VECTORS.json').read_text())
 with tempfile.TemporaryDirectory() as td:
  t=Path(td)
  for a in v['apps']:
   goal=json.loads((ROOT/f"goals/app{a['number']}.json").read_bytes());files={k:decode(v['files'][n]) for k,n in a['inputs'].items()}
   actual=proof.execute(t,goal,files)
   assert len(actual)==len(a['outputs'])
   for expected,row in zip(a['outputs'],actual):
    assert (row['label'],row['preview'],row['format'])==(expected['label'],expected['preview'],expected['format'])
    assert proof.exported(row)==(decode(expected['export']) if expected['export'] else None)
   print('PASS exact locked runtime vector app',a['number'],flush=True)
  goal=json.loads((ROOT/'goals/app5.json').read_bytes());proof.execute(t,goal,{'document':decode(v['files'][v['negative']['input']])},hold=True)
  print('PASS locked DTD input rejected',flush=True)
if __name__=='__main__':main()
