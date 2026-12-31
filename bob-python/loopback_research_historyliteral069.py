"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_historyliteral_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_historyliteral_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);raise AssertionError(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[] and reads==f.URLS,(queries,reads)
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
  for i,q in enumerate(["Otworz "+URLS[0],Q,"Otworz "+URLS[1],Q,BAD,H,MISSING]):
   if i==2:
    view=call("browser066",{"op":"open","address":URLS[1]})[0]
    shared=call("browser066",{"op":"share","id":view["entry"]["id"]})[0]
    events=[];result=shared["chat"]
   else:
    events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x)
   a=anchor();answer=result["answer"]
   if i in (0,2):assert a["url"]==URLS[i//2] and a["page_body_indexes069"]
   else:
    assert not any("preview" in e for e in events)
    if i in (1,6):assert HOLD in answer
    if i in (3,5):assert SUCCESS in answer and GOOD in answer
    if i==4:assert MALFORMED in answer
    if i==5:assert a["sources"]==[URLS[1]]
    if i==6:assert a["sources"]==[]
    assert all(v not in answer for v in [METADATA,REVERSE,SPLIT,"UNVERIFIED"])
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: actual exact saved-body phrase lookup across two pages, malformed/absent hold; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
