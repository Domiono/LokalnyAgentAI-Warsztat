"""Actual local GUI HTTP streaming entrypoint; not a browser UI substitute."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from goal_flow_fixture068 import FILES,STEPS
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
   try:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0])
   finally:db.close()
  prefix=None
  for i,(q,e) in enumerate(STEPS):
   if i==8:(d/"Broken.png").write_bytes(FILES["Obraz.png"])
   if i==12:(d/"Broken.json").write_bytes(FILES["Config.json"])
   events=call('chat_stream',{"text":q})
   result=next((x["result"] for x in events if "result" in x),None)
   assert result is not None,events;ans=result["answer"];assert e in ans,(i,ans)
   if i in (6,11):
    if i==11:assert "wynik powtórzeń niepotwierdzony" in ans
    row=cp();assert row["phase"]=="blocked" and row["next"]==1;prefix=row["reports"][0]
   if i in (8,12):
    row=cp();assert row["phase"]=="done" and row["next"]==2 and row["reports"][0]==prefix
   if i in (0,3,5):assert sum("progress" in x for x in events)==2,events
  assert {n:(d/n).read_bytes() for n in FILES if n not in ("Broken.png","Broken.json")}=={n:b for n,b in FILES.items() if n not in ("Broken.png","Broken.json")}
  assert (d/"Broken.json").read_bytes()==FILES["Config.json"]
  call('close',{})
  proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS actual localhost /api/chat_stream: 13 natural goal/clarification/resume inputs, progress events and verified SQLite checkpoint prefix. Not browser UI proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
