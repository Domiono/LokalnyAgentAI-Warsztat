"""Actual stream entrypoint + explicit approval API, not native UI proof."""
import os,sys,subprocess,tempfile,json,urllib.request,urllib.parse,urllib.error
from pathlib import Path
from goal_repair_follow_fixture068 import FILES,EXPECTED,DRIFT,PRE,POST
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 for n,b in FILES.items():(d/n).write_bytes(b)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  def call(action,data):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
   with urllib.request.urlopen(req,timeout=60) as response:return json.loads(response.read().decode()) if action!="chat_stream" else [json.loads(x) for x in response.read().decode().splitlines() if x.strip()]
  def send(q,e):
   events=call("chat_stream",{"text":q});result=next(x["result"] for x in events if "result" in x);assert e in result["answer"],result;return result
  for q,e in PRE:
   result=send(q,e);assert (d/"Config.json").read_bytes()==FILES["Config.json"]
  assert len(result["proposals"])==1;key=result["proposals"][0]["id"]
  (d/"Config.json").write_bytes(DRIFT)
  try:
   call("apply",{"id":key});raise AssertionError("stale approval succeeded")
  except urllib.error.HTTPError as ex:assert "Aktualny wynik różni się" in ex.read().decode(),ex
  assert (d/"Config.json").read_bytes()==DRIFT
  (d/"Config.json").write_bytes(FILES["Config.json"])
  r=call("apply",{"id":key});assert "Zapisano Config.json" in r["answer"],r;assert (d/"Config.json").read_bytes()==EXPECTED
  for i,(q,e) in enumerate(POST):
   r=send(q,e)
   if i==3:assert "1. Second.json" in r["answer"] and "2. Third.json" in r["answer"] and not r["proposals"],r
   if i==4:assert len(r["proposals"])==1 and r["proposals"][0]["path"]=="Third.json",r
   assert {n:(d/n).read_bytes() for n in FILES if n!="Config.json"}=={n:b for n,b in FILES.items() if n!="Config.json"}
  call("close",{});proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS localhost goal repair follow-up, stale approval, local verified apply, ambiguity and mixed hold.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
