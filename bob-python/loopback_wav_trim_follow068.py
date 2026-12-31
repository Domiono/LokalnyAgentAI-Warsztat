"""Actual local GUI HTTP streaming entrypoint; not a browser UI substitute."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from wav_trim_follow_fixture068 import FILES,PRE,CONTROL,POST,EXPECTED,STEREO,OUT,TAMPER
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 for n,b in FILES.items():
  target=d/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
 memory=d/'memory.sqlite';env={**os.environ,'HOME':td,'USERPROFILE':td}
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment
  assert u.hostname=="127.0.0.1"
  def call(action,data):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
   with urllib.request.urlopen(req,timeout=60) as r:body=r.read().decode()
   return [json.loads(line) for line in body.splitlines() if line.strip()]
  def cp():
   db=sqlite3.connect(memory)
   try:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_wav_receipt068'").fetchone()[0])
   finally:db.close()
  def send(q,e):
   events=call('chat_stream',{"text":q});result=next((x["result"] for x in events if "result" in x),None)
   assert result and e in result["answer"],result;return result
  for i,(q,e) in enumerate(PRE):
   send(q,e)
   if i<3:assert not (d/OUT).exists()
  assert (d/OUT).read_bytes()==EXPECTED and (d/"Nagranie.wav").read_bytes()==FILES["Nagranie.wav"]
  row=cp();assert row["phase"]=="verified" and row["spec"]["format"]=="wav" and row["spec"]["frames"]==4 and row["spec"]["lead"]==2 and row["spec"]["tail"]==3
  stamp=(d/OUT).stat().st_mtime_ns
  for q,e in CONTROL:
   send(q,e);assert cp()==row and (d/OUT).stat().st_mtime_ns==stamp
  (d/OUT).write_bytes(TAMPER)
  send("Sprawdź zapis kopii WAV","Nie potwierdziłem trwałego zapisu");assert cp()["phase"]=="blocked" and (d/OUT).read_bytes()==TAMPER
  send("Odrzuć zapis kopii WAV","Odrzuciłem tylko lokalny zapis");assert (d/OUT).read_bytes()==TAMPER
  for i,(q,e) in enumerate(POST):
   r=send(q,e)
   if i<3:assert not (d/"Wynik.wav").exists()
   if i==1:assert "1. Nagranie.wav" in r["answer"] and "2. Stereo.wav" in r["answer"]
  assert (d/"Wynik.wav").read_bytes()==STEREO and cp()["spec"]["channels"]==2
  assert {n:(d/n).read_bytes() for n in FILES}==FILES and (d/OUT).read_bytes()==TAMPER
  call('close',{})
  proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS actual localhost WAV goal->copy, explicit consent, retained bytes, receipt mismatch and no replay; not native UI proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
