"""Actual local HTTP chat entrypoint, no browser UI claim."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse,hashlib
from pathlib import Path
from derived_goal_fixture068 import RAW,STEPS,EXPECTED_RGB
from image_palette055 import decode_opaque
with tempfile.TemporaryDirectory() as td:
 d=Path(td);(d/'grafika.png').write_bytes(RAW);memory=d/'memory.sqlite';env={**os.environ,'HOME':td,'USERPROFILE':td}
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split('adres: ',1)[1];u=urllib.parse.urlsplit(addr);base=f'{u.scheme}://{u.netloc}';token=u.fragment;assert u.hostname=='127.0.0.1'
  def call(action,data):
   req=urllib.request.Request(base+'/api/'+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={'Content-Type':'application/json','X-Agent-Token':token},method='POST')
   with urllib.request.urlopen(req,timeout=60) as r:return [json.loads(x) for x in r.read().decode().splitlines() if x.strip()]
  def cp():
   with sqlite3.connect(memory) as db:
    row=db.execute("SELECT value FROM chat_options WHERE name='local_artifact_receipt068'").fetchone();return None if row is None else json.loads(row[0])
  first=None;snapshot=None
  for i,(q,e) in enumerate(STEPS):
   if i==4:(d/'mini.png').write_bytes(b'tampered')
   events=call('chat_stream',{'text':q});r=next(x['result'] for x in events if 'result' in x);assert e in r['answer'],(i,r['answer'])
   if i==0:
    first=(d/'mini.png').read_bytes();assert decode_opaque(first)==(64,32,EXPECTED_RGB);snapshot=cp();assert snapshot['phase']=='verified' and snapshot['spec']['output_sha']==hashlib.sha256(first).hexdigest();assert any('progress' in x for x in events)
   if i in (1,2,3):assert (d/'mini.png').read_bytes()==first and cp()==snapshot
   if i in (4,5):assert (d/'mini.png').read_bytes()==b'tampered' and cp()['phase']=='blocked'
   if i==6:assert cp() is None and (d/'mini.png').read_bytes()==b'tampered'
   if i==7:
    out=(d/'druga.png').read_bytes();assert decode_opaque(out)==(64,32,EXPECTED_RGB);assert cp()['spec']['output_sha']==hashlib.sha256(out).hexdigest()
  assert (d/'grafika.png').read_bytes()==RAW;call('close',{});proc.communicate(timeout=10);assert proc.returncode==0
  print('PASS actual localhost /api/chat_stream 9 inspect→derive/verify/collision/tamper/discard inputs, actual PNG pixels/hash and exact sources')
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
