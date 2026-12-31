"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_twoquestions_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_twoquestions_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.URLS,(queries,reads)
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
  for i,q in enumerate([Q,Q2,Q3]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   assert any("preview" in e for e in events) and "UNVERIFIED" not in result["answer"]
   if i==0:
    assert EXPECTED in result["answer"] and a["sources"]==URLS[:2]
    assert [x["sources"][0]["source"] for x in a["research_questions069"]]==[1,2]
   elif i==1:
    assert EXPECTED in result["answer"] and REUSE in result["answer"]
    assert a["sources"]==[URLS[2]] and a["read_sources"][0]["citation_indexes"]==[0,1]
    assert a["read_sources"][0]["excerpts"]==BODY[2]
   else:
    assert PARTIAL in result["answer"] and a["sources"]==[URLS[3]] and not a["research_questions069"][1]["sources"]
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: two independent natural questions, reused body, honest partial; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
