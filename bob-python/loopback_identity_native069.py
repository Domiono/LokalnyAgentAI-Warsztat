"""Actual local GUI streaming route counterpart to native UI fixture."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from identity_native069_fixture import *
SERVER=r"""
import gui,web_search,public_web,identity_native069_fixture as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.READS,(queries,reads)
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
   finally:db.close()
  for q,provider,selected,expected,site in CASES:
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor();check_anchor(a,selected)
   previews=[e["preview"] for e in events if "preview" in e]
   assert [p["url"] for p in previews]==provider,previews
   for i,p in enumerate(previews):
    assert (DEFERRED if i==1 else f"źródło [S{1 if i==0 else 2}]") in p["text"],p
    if i==1:assert "[S" not in p["text"]
   events=call("chat_stream",{"text":FOLLOW});result=next(x["result"] for x in events if "result" in x)
   assert expected in result["answer"] and site in result["answer"]
   assert anchor()["read_sources"]==a["read_sources"] and not any("preview" in e for e in events)
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream two source identity cases, exact preview order and final evidence; native UI pending.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
