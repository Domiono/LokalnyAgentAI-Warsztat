"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_refresh_set_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_refresh_set_fixture069 as f
gui.public_status=lambda:True
queries=[];read,reads=f.reader()
def search(q):queries.append(q);return f.search(q)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==f.URLS+[f.URLS[1]]*2,(queries,reads)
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
  for i,q in enumerate([Q,REFRESH,REPORT,REFRESH]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   if i==0:assert a["sources"]==URLS and a["source_synthesis068"]["state"]=="conflicting";saved=a["read_sources"]
   elif i==1:
    assert EXPECTED in result["answer"] and "Powtórzony tekst" in result["answer"] and a["sources"]==URLS and a["read_sources"][0]==saved[0] and a["read_sources"][1]!=saved[1]
    assert a["source_synthesis068"]["state"]=="shared" and "goal_public068" not in a and "99 kg" not in str(a["read_sources"]) and NUMERIC[1] not in str(a["read_sources"])
    current=a["read_sources"]
   elif i==2:
    assert a["read_sources"]==current and a["research_export_mode068"]=="evidence"
    raw=result["history"][-1]["research_report"]
    assert NUMERIC[0] in raw and NUMERIC[1] not in raw and all(u in raw for u in URLS),raw
    assert not any("preview" in e or e.get("research_active") is True for e in events)
   else:assert MISSING in result["answer"] and a["sources"]==URLS and a["read_sources"]==current,a
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: conflict→selected source refresh→recomputed set→local report→irrelevant fresh body held; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
