"""Authenticated actual localhost chat stream, exact returned HTML (not UI substitute)."""
import os,sys,subprocess,tempfile,json,urllib.request,urllib.parse,urllib.error
from pathlib import Path
from draft_print_fixture069 import *
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();(project/'untouched.txt').write_bytes(b"untouched")
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  def call(action,data,auth=True):
   headers={"Content-Type":"application/json"}
   if auth:headers["X-Agent-Token"]=token
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers=headers,method="POST")
   with urllib.request.urlopen(req,timeout=60) as r:body=r.read().decode()
   return [json.loads(line) for line in body.splitlines() if line.strip()]
  try:call("chat_stream",{"text":"Przygotuj dokument do druku"},False);raise AssertionError("unauthorized worked")
  except urllib.error.HTTPError as e:assert e.code in (401,403),e.code
  def send(q):return next(x["result"] for x in call('chat_stream',{"text":q}) if "result" in x)
  for q,e in PRE:assert send(q)["answer"]==e
  assert "draft_print_html069" not in send(MIXED)["history"][-1]
  r=send(PRINT);check(r["history"][-1]["draft_print_html069"].encode(),FULL,TITLE)
  assert send(CHANGE)["answer"]==REVISED
  r=send(PRINT2);check(r["history"][-1]["draft_print_html069"].encode(),REVISED,"")
  docs=[row["draft_print_html069"] for row in r["history"] if row.get("draft_print_html069")];assert len(docs)==2;check(docs[0].encode(),FULL,TITLE)
  assert send("Cofnij zmianę tekstu")["answer"]==FULL
  assert {x.name:x.read_bytes() for x in project.iterdir()}=={"untouched.txt":b"untouched"}
  call("close",{});proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS authenticated actual localhost chat stream: two exact printable documents, old remains, edit/undo, unauthorized rejected; no project writes. Not browser UI proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
