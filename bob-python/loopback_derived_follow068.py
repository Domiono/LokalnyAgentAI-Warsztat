"""Actual local streamed chat follow-up lifecycle; no browser UI claim."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse,hashlib
from pathlib import Path
from derived_follow_fixture068 import RAW,STEPS,MUTATIONS,pixels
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
   with sqlite3.connect(memory) as db:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_artifact_receipt068'").fetchone()[0])
  first=small=final=saved=None
  for i,(q,e) in enumerate(STEPS):
   for name,raw in MUTATIONS.get(i,{}).items():(d/name).write_bytes(raw)
   events=call('chat_stream',{'text':q});r=next(x['result'] for x in events if 'result' in x);assert e in r['answer'],(i,r['answer'])
   if i==0:first=(d/'mini.png').read_bytes();assert decode_opaque(first)==(128,64,pixels(128));saved=cp()
   if i in (1,2):assert cp()==saved and not (d/'mini_64px_2.png').exists()
   if i==3:
    small=(d/'mini_64px_2.png').read_bytes();assert decode_opaque(small)==(64,32,pixels(64));assert cp()['spec']['source_sha']==hashlib.sha256(first).hexdigest()
   if i==4:
    final=(d/'najmniejsza.png').read_bytes();assert decode_opaque(final)==(32,16,pixels(32));saved=cp();assert saved['spec']['source_sha']==hashlib.sha256(small).hexdigest() and saved['spec']['output_sha']==hashlib.sha256(final).hexdigest()
   if i==5:assert cp()==saved and (d/'najmniejsza.png').read_bytes()==final
   if i==6:assert cp()==saved
   if i==8:assert not (d/'stale.png').exists() and (d/'fresh.png').read_bytes()==b'tampered'
  assert (d/'grafika.png').read_bytes()==RAW and (d/'mini.png').read_bytes()==first and (d/'mini_64px_2.png').read_bytes()==small and (d/'mini_64px.png').read_bytes()==b'existing collision'
  call('close',{});proc.communicate(timeout=10);assert proc.returncode==0;print('PASS actual localhost /api/chat_stream 9 contextual PNG follow-up inputs, proposal/confirmation, collision/drift hold, exact output SHA and pixels')
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
