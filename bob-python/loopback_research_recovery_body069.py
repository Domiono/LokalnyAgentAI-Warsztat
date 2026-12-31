"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_recovery_body_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_recovery_body_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[];special=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
def specialized(scope,q):special.append((scope,q));return f.specialized(scope,q)
web_search.search=search;web_search.specialized=specialized;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and special==[('wiki',f.QUERY)] and reads==f.READS,(queries,special,reads)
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
  for i,q in enumerate([Q,FOLLOW,FOLLOW]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i==0:assert a["sources"]==URLS and a["source_synthesis068"]["state"]=="single";saved=a["read_sources"];assert EXTRA in saved[0]["excerpts"] and saved[0]["excerpts"].index(EXTRA) in saved[0]["body_indexes"] and saved[0]["excerpts"].index(EXTRA) not in saved[0]["citation_indexes"],saved[0]
   elif i==1:assert a["sources"]==URLS+REFS and a["read_sources"][:2]==saved and EXPECTED in result["answer"] and DISTINCT in result["answer"] and TRAP not in result["answer"] and any("preview" in e for e in events)
   else:assert "Nie znalazłem pasujących, bezpiecznych odnośników" in result["answer"] and not any("preview" in e or e.get("research_active") is True for e in events)
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: irrelevant general body→restricted provider→explicit observed external refs→duplicate and new body provenance; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
