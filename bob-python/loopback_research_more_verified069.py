"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_more_verified_fixture069 import *
SERVER=r"""
import gui,web_search,public_web,research_more_verified_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):n=len(queries);queries.append(q);return f.search(n,q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY]*3 and reads==f.URLS,(queries,reads)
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
  for i,q in enumerate([Q,MORE,FOLLOW,MORE,MORE,FOLLOW]):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor()
   expected=["Sprawdziłem publiczne strony",HELD,BODIES[0],BODIES[2],LIMIT,BODIES[2]][i]
   assert expected in result["answer"] and "UNVERIFIED" not in result["answer"]
   if i==0:
    assert a["sources"]==URLS[:1] and any("preview" in e for e in events)
    prior=a["read_sources"]
   elif i in (1,2):
    assert a["sources"]==URLS[:1] and a["read_sources"]==prior and a["research_seen"]==URLS[:2] and a["research_round"]==2
    if i==2:assert not any("preview" in e for e in events)
   else:
    assert a["sources"]==URLS[2:] and a["research_round"]==3 and a["research_seen"]==URLS
    if i==3:saved=a
    else:assert a==saved and not any("preview" in e for e in events)
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: ordinary continuation retains verified answer after failed round, skips attempted URL, stops at third; exact provider trace. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
