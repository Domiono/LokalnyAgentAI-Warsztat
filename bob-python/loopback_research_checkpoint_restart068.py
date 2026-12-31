"""Local actual socket disconnect, persisted saved checkpoint and OS restart."""
import tempfile,time,http.client,urllib.request,urllib.parse,json
from pathlib import Path
from research_checkpoint_restart_fixture068 import *
with tempfile.TemporaryDirectory() as td:
 d=Path(td);p=None
 try:
  def open_server(restart=False):
   global p
   p,addr=start(d,restart);u=urllib.parse.urlsplit(addr)
   assert u.hostname=="127.0.0.1"
   return u,{"Content-Type":"application/json","X-Agent-Token":u.fragment}
  def call(u,h,action,data):
   req=urllib.request.Request(f"http://{u.netloc}/api/{action}",data=json.dumps(data).encode(),headers=h,method="POST")
   with urllib.request.urlopen(req,timeout=20) as r:body=r.read().decode()
   return [json.loads(line) for line in body.splitlines() if line.strip()]
  u,h=open_server()
  conn=http.client.HTTPConnection(u.hostname,u.port,timeout=10)
  conn.request("POST","/api/chat_stream",body=json.dumps({"text":Q}).encode(),headers=h);response=conn.getresponse();assert response.status==200
  while True:
   ev=json.loads(response.readline())
   if ev.get("preview"):break
  deadline=time.monotonic()+8
  while not (d/"second").exists() and time.monotonic()<deadline:time.sleep(.02)
  assert (d/"second").exists()
  response.close();conn.close()
  deadline=time.monotonic()+8
  while time.monotonic()<deadline:
   try:rows,a=checkpoint(d);break
   except (AssertionError,KeyError):time.sleep(.05)
  else:raise AssertionError("Checkpoint not saved")
  call(u,h,"close",{});finish(p);p=None
  u,h=open_server(True);assert history(d)==rows
  ev=call(u,h,"chat_stream",{"text":RESUME});r=next(x["result"] for x in ev if "result" in x);assert RESUMED in r["answer"] and BODY[0] in r["answer"] and BODY[1] not in r["answer"] and not any("preview" in e or e.get("research_active") is True for e in ev)
  new_rows,b=checkpoint(d);assert new_rows[:len(rows)]==rows and b==a
  call(u,h,"close",{});finish(p);p=None
  print("PASS actual local stream disconnect, complete persistent checkpoint save, new OS process with same SQLite, exact previous history/anchor and offline restore; zero GET")
 finally:
  if p is not None and p.poll() is None:p.terminate();p.wait(timeout=10)
