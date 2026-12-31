"""Actual local GUI HTTP streaming and binary endpoint, with optional real SDK."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse,urllib.error
from pathlib import Path
import docx_program069 as doc
from app_intent_fixture069 import FIRST,ASK,BUILD
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();memory=d/'memory.sqlite';env={**os.environ,'HOME':td,'USERPROFILE':td}
 proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  def call(action,data,auth=True):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token if auth else "wrong"},method="POST")
   try:
    with urllib.request.urlopen(req,timeout=240) as r:return r.status,r.headers["Content-Type"],r.read()
   except urllib.error.HTTPError as e:return e.code,e.headers["Content-Type"],e.read()
  def send(q):
   code,_,body=call("chat_stream",{"text":q});assert code==200
   events=[json.loads(line) for line in body.splitlines() if line.strip()];reply=next(e["result"] for e in events if "result" in e)
   assert "model_archive" not in reply;return reply
  def download(row,apk=False):return call("chat_app_archive069",{"id":row["app_archive069"]["id"],"apk":apk})
  first=send(FIRST);row=first["history"][-1]
  assert "Przygotowałem działające źródła" in first["answer"]
  assert download(row)==(200,"application/zip",doc.source_archive())
  assert download(row,True)[0]==400
  assert call("chat_app_archive069",{"id":row["app_archive069"]["id"],"apk":False},False)[0]==403
  ask=send(ASK);assert ask["history"][-1]["app_archive069"]["state"]=="source_ready"
  built=send(BUILD);r=built["history"][-1]
  if doc.toolchain_status():
   assert r["app_archive069"]["state"]=="apk_ready",built
   code,mime,apk=download(r,True);assert code==200 and mime=="application/vnd.android.package-archive"
   with sqlite3.connect(memory) as db:a=json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   assert doc.verified_apk(download(r)[2],a)==apk
   assert "APK jest już" in send(BUILD)["answer"]
  else:assert r["app_archive069"]["state"]=="source_ready"
  assert "Nie instaluję" in send("zainstaluj tę aplikację")["answer"]
  assert not list(project.iterdir())
  call("close",{});proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS actual localhost chat/app binary authorization, source and "+("real APK" if doc.toolchain_status() else "no-SDK hold")+"; no install or project write. Not native browser proof.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
