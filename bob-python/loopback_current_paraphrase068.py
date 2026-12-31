"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from current_paraphrase_fixture068 import *
SERVER=r"""
import gui,web_search,public_web,current_paraphrase_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.SEARCHES[0],*f.SEARCHES] and reads==f.URLS[:2]+f.URLS,(queries,reads)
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
  for i,q in enumerate([Q,Q,Q2,"Ile za rok?",Q3,Q4,PRIV]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i in (0,1,2,4):assert NOTE in result["answer"] and a["goal_public068"]["last_step"]["status"]=="inconclusive" and any("preview" in e for e in events)
   elif i==3:assert "1200.00 PLN" in result["answer"] and not any("preview" in e or e.get("research_active") is True for e in events)
   elif i==5:assert "Nie potwierdziłem aktualnych informacji" in result["answer"] and a["source_synthesis068"]["state"]=="unknown"
   else:assert HOLD in result["answer"] and not any("preview" in e or e.get("research_active") is True for e in events)
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: natural recency fresh, local arithmetic, offline and privacy held; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
