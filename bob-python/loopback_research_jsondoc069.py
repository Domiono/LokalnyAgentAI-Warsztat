"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_jsondoc_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_jsondoc_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==[f.URL,f.BAD_URL,f.DOC_URL],(queries,reads)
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
  for i,q in enumerate([Q,BAD,DOC,FOLLOW,POINTER,MISSING]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i==0:assert a["sources"]==[URL];prior=a["read_sources"]
   elif i==1:assert a["read_sources"]==prior and "Nie potwierdziłem" in result["answer"]
   elif i==2:
    assert a["url"]==DOC_URL and EXPECTED in result["answer"] and any("preview" in e for e in events)
    fields=a["json_document069"];assert fields["fields"]==[["/enabled","boolean","true"],["/limits/maxRequests","number","128"],["/limits/ratio","number","0.125"],["/release/version","string","2.5.0"]] and fields["omitted"]==2
    assert "fixture@example.org" not in str(a) and "SYNTHETIC_SECRET" not in str(a)
   else:
    assert a["json_document069"]==fields and not any("preview" in e or e.get("research_active") is True for e in events)
    if i==3:assert "/release/version" in result["answer"] and "2.5.0" in result["answer"] and "/limits/maxRequests" not in result["answer"]
    elif i==4:assert "/limits/maxRequests" in result["answer"] and "128" in result["answer"]
    else:assert "Nie potwierdziłem" in result["answer"]
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: actual linked public JSON→strict duplicate rejection→typed scalar pointers→local field follow-ups; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
