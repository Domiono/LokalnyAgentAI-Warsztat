"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from direct_proof_fixture068 import *
SERVER=r"""
import gui,web_search,public_web,direct_proof_fixture068 as f
gui.public_status=lambda:True
reads,read=f.fixture();queries=[]
def search(q):queries.append(q);raise AssertionError("Unexpected broad search")
web_search.search=search;public_web.read_url=read;gui.main()
assert not queries and reads==f.URLS[:2]+f.URLS[:1]+f.URLS[2:5],(queries,reads)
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
  for i,q in enumerate([Q,"Szukaj dalej",RETRY,RETRY,Q2,Q3]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i==0:assert a["sources"]==[URLS[1]] and INCOMPLETE in result["answer"];saved=a["read_sources"][0]
   elif i==1:assert "Podaj dwa nowe adresy" in result["answer"] and not any("preview" in e or e.get("research_active") is True for e in events)
   elif i==2:assert SHARED in result["answer"] and a["read_sources"][0]==saved and a["sources"]==[URLS[1],URLS[0]]
   elif i==3:assert "Nie ma jednego brakującego odczytu" in result["answer"] and not any("preview" in e or e.get("research_active") is True for e in events)
   elif i==4:assert INCOMPLETE in result["answer"] and [x["state"] for x in a["direct_slots068"]]==["full","partial"]
   else:assert [x["state"] for x in a["direct_slots068"]]==["full","duplicate"] and a["sources"]==URLS[5:]
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: failed requested URL→one direct retry→shared/partial/duplicate evidence; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
