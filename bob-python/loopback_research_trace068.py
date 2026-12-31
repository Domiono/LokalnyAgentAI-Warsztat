"""Actual local GUI HTTP streaming entry, actual existing general chat routes."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse
from pathlib import Path
from research_trace_fixture068 import *
from research_measure_fixture067 import Q as MQ,FOLLOW as MF,EXPECTED as ME,BODY as MB
SERVER=r"""
import gui,web_search,public_web,research_trace_fixture068 as f,research_measure_fixture067 as m
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q) if q==f.QUERY else m.search(q)
def read(u):reads.append(u);return f.read(u) if u in f.URLS else m.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,"Urządzenie Alfa masy","Urządzenie Beta masy"] and reads==f.URLS+[f.URLS[1]]+m.URLS,(queries,reads)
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
  prompts=[(Q,CONFLICT),(ASK,CHOICE_EXPECTED),(CHOOSE,RESOLVE_EXPECTED),(SECOND,SOURCE_EXPECTED),(CERTAIN,CERTAIN_EXPECTED),(FRESH,"Ponowny odczyt tego samego publicznego źródła"),(MQ,"Pola z pasującym odczytem: 2/2"),(MF,ME),(ASK,"To różnica obliczona lokalnie"),(MF,ME),("Skąd 7.5 kg?","To wartość wejściowa")]
  for i,(q,expected) in enumerate(prompts):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);a=anchor();assert expected in result["answer"],(i,result)
   if i in (0,6):assert any(e.get("research_active") is True for e in events) and any("preview" in e for e in events),(i,events)
   elif i==5:assert any(e.get("research_active") is True for e in events),(i,events)
   else:assert not any("preview" in e or e.get("research_active") is True for e in events),i
   if i==1:assert len(a["evidence_trace068"]["proof"])==2
   if i==2:assert "evidence_trace068" not in a and NUMERIC[1] in result["answer"] and NUMERIC[0] not in result["answer"]
   if i==8:assert all(v in result["answer"] for v in MB)
   if i==10:assert MB[0] in result["answer"] and MB[1] not in result["answer"]
  call("close",{})
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS actual localhost /api/chat_stream: natural evidence cursor→exact proof→ordinal source→certainty→explicit refresh→derived arithmetic; 3 searches/5 reads. Not browser UI runtime proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
