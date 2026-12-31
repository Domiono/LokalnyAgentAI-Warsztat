"""Actual local GUI HTTP streaming entrypoint; not a browser UI substitute."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from goal_report_fixture068 import FILES,PRE,PARTIAL,check_doc
STEPS=PRE+PARTIAL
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
  saved=None
  for i,(q,e) in enumerate(STEPS):
   events=call('chat_stream',{"text":q});result=next((x["result"] for x in events if "result" in x),None)
   assert result is not None,events;ans=result["answer"];assert e in ans,(i,ans)
   if i in (0,3):saved=cp()
   if i in (1,2,4):assert cp()==saved and not any("progress" in x for x in events),events
   if i==1:assert "goal_report_html" not in result["history"][-1]
   if i in (2,4):
    raw=result["history"][-1]["goal_report_html"].encode()
    with sqlite3.connect(memory) as db:a=json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
    assert check_doc(raw,i==4)==a["goal_report068"]["html_sha"]
  assert {n:(d/n).read_bytes() for n in FILES}==FILES
  call('close',{})
  proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS actual localhost /api/chat_stream: five real goal/report inputs; exact HTML digest and no checkpoint change for report. Not browser UI proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
