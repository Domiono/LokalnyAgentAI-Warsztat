"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_synthesis_fixture068 import *
SERVER=r"""
import gui,web_search,public_web,research_synthesis_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,"masa silnika Vega",f.CURRENT_Q,f.CURRENT_Q,f.UNKNOWN_Q] and len(reads)==9,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);memory=d/"memory.sqlite";env={**os.environ,"HOME":td,"USERPROFILE":td}
 proc=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(memory),"--no-browser","--photo-only"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  def call(action,data):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
   with urllib.request.urlopen(req,timeout=60) as r:body=r.read().decode()
   return [json.loads(line) for line in body.splitlines() if line.strip()]
  def anchor():
   db=sqlite3.connect(memory)
   try:return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   except sqlite3.OperationalError:
    return json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   finally:db.close()
  for i,q in enumerate([Q,Q,EXPLICIT,CURRENT,CURRENT,UNKNOWN]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   synth=a["source_synthesis068"];step=a["goal_public068"]["last_step"]
   if i<3:
    assert synth["state"]=="conflicting" and step["status"]=="inconclusive" and CONFLICT in result["answer"] and all(v in result["answer"] for v in NUMERIC) and "99 kg" not in result["answer"]
    if i==1:assert synth["time"]=="cached_not_current" and not any("preview" in e or e.get("research_active") is True for e in events)
    else:assert a["goal_public068"]["network"]=="public_read" and any("preview" in e for e in events)
   elif i in (3,4):
    assert synth["time"]=="current_unconfirmed" and step["status"]=="inconclusive" and CURRENT_NOTE in result["answer"] and a["goal_public068"]["network"]=="public_read"
   else:assert synth["state"]=="unknown" and step["status"]=="inconclusive"
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: natural conflict evidence→local repeat→explicit/current fresh→unknown; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
