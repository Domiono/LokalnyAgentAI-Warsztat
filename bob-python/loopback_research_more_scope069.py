"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_more_scope_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_more_scope_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[];special=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
def specialized(scope,q):special.append((scope,q));return f.specialized(scope,q)
web_search.search=search;web_search.specialized=specialized;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and special==[('wiki',f.QUERY)]*3 and reads==[f.GENERAL]+f.URLS+[f.DECOY],(queries,special,reads)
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
  for i,q in enumerate([Q,SWITCH,SELECT,MORE,MORE,MORE]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i==0:assert a["sources"]==[GENERAL]
   elif i==1:assert a["kind"]=="search" and a["scope"]=="wiki"
   elif i==2:assert a["sources"]==URLS[:1] and a["research_provider061"]=="wiki"
   elif i==3:
    assert EXPECTED in result["answer"] and a["sources"]==URLS[1:] and a["research_provider061"]=="wiki" and a["research_round"]==2
    assert DECOY in a["research_seen"] and TRAP not in a["research_seen"] and any("preview" in e for e in events)
    saved=a["read_sources"]
   elif i==4:
    assert HELD in result["answer"] and a["read_sources"]==saved and a["research_round"]==3
    assert not any("preview" in e for e in events)
   else:assert LIMIT in result["answer"] and a["read_sources"]==saved and a["research_round"]==3 and not any("preview" in e for e in events)
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: natural question→selected Wikipedia scope→actual bounded continuation→exhaustion retains proof; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
