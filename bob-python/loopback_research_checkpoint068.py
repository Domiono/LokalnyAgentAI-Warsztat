"""Actual loopback stream disconnect mid-second page, persistence, no auto replay."""
import os,sys,subprocess,tempfile,json,time,sqlite3,urllib.request,urllib.parse,http.client,socket
from pathlib import Path
from research_checkpoint_fixture068 import *
SERVER=r'''
import time,os
from pathlib import Path
import gui,web_search,public_web,research_stop059,research_checkpoint_fixture068 as f
gui.public_status=lambda:True
signals=Path(os.environ["BOB_QA_SIGNALS"]);queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):
 reads.append(u)
 if u==f.URLS[1] and reads.count(u)==1:
  (signals/"second").touch()
  until=time.monotonic()+15
  while time.monotonic()<until:
   research_stop059.check();time.sleep(.025)
  raise AssertionError("Stop was not observed")
 return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,f.QUERY] and reads==[f.URLS[0],f.URLS[1],f.URLS[1]],(queries,reads)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);memory=d/"memory.sqlite";env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_SIGNALS":td}
 proc=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(memory),"--no-browser","--photo-only"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  headers={"Content-Type":"application/json","X-Agent-Token":token}
  conn=http.client.HTTPConnection(u.hostname,u.port,timeout=10)
  conn.request("POST","/api/chat_stream",body=json.dumps({"text":Q}).encode(),headers=headers);response=conn.getresponse();assert response.status==200
  while True:
   ev=json.loads(response.readline()); 
   if ev.get("preview"):break
  deadline=time.monotonic()+5
  while not (d/"second").exists() and time.monotonic()<deadline:time.sleep(.02)
  assert (d/"second").exists()
  response.close();conn.close()
  def anchor():
   db=sqlite3.connect(memory)
   try:
    row=db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()
    return json.loads(row[0]) if row else {}
   finally:db.close()
  deadline=time.monotonic()+8
  while not anchor().get("interrupted_public068") and time.monotonic()<deadline:time.sleep(.05)
  a=anchor();assert a["sources"]==URLS[:1] and a["interrupted_public068"] is True,a
  def call(action,data):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data).encode(),headers=headers,method="POST")
   with urllib.request.urlopen(req,timeout=20) as r:body=r.read().decode()
   return [json.loads(line) for line in body.splitlines() if line.strip()]
  ev=call("chat_stream",{"text":RESUME});r=next(x["result"] for x in ev if "result" in x);assert RESUMED in r["answer"] and BODY[0] in r["answer"] and BODY[1] not in r["answer"] and not any("preview" in e or e.get("research_active") is True for e in ev)
  assert anchor()["read_sources"]==a["read_sources"]
  ev=call("chat_stream",{"text":MORE});r=next(x["result"] for x in ev if "result" in x);assert BODY[1] in r["answer"]
  call("close",{});out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual loopback socket disconnect during second read, SQLite incomplete checkpoint, offline resume, explicit continuation only missing URL")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
