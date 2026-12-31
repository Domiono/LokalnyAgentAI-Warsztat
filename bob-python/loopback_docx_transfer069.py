"""Real local HTTP picker endpoint authentication, epoch, exact source and optional SDK."""
import os,sys,subprocess,tempfile,json,urllib.request,urllib.parse,urllib.error,base64,sqlite3
from pathlib import Path
import docx_program069 as doc
from docx_transfer_fixture069 import IMPORT,IMPORT_BUILD
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir();memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"HOME":td,"USERPROFILE":td})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1];u=urllib.parse.urlsplit(url);base=f"{u.scheme}://{u.netloc}";assert u.hostname=="127.0.0.1"
  def call(action,data,auth=True):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":u.fragment if auth else "wrong"},method="POST")
   try:
    with urllib.request.urlopen(req,timeout=240) as r:return r.status,r.read()
   except urllib.error.HTTPError as e:return e.code,e.read()
  def send(q):
   code,body=call("chat_stream",{"text":q});assert code==200
   return next(e["result"] for e in map(json.loads,body.splitlines()) if "result" in e)
  def pick(r,raw,auth=True):
   row=r["history"][-1]
   body={"id":row["docx_import069"]["id"],"data":base64.b64encode(raw).decode(),"turn_epoch068":r["chat_epoch068"]}
   code,data=call("chat_docx_import069",body,auth);return code,json.loads(data)
  r=send(IMPORT);assert pick(r,doc.source_archive(),False)[0]==403
  code,wrong=pick(r,doc.source_archive()+b"x");assert code==200 and "Nie potwierdziłem identycznych" in wrong["answer"]
  assert pick(r,doc.source_archive())[0]==400
  code,out=pick(wrong,doc.source_archive());assert code==200 and "Wczytałem i potwierdziłem" in out["answer"]
  id=out["history"][-1]["app_archive069"]["id"];assert call("chat_app_archive069",{"id":id,"apk":False})==(200,doc.source_archive())
  r=send(IMPORT_BUILD);code,built=pick(r,doc.source_archive());assert code==200
  row=built["history"][-1]["app_archive069"]
  if doc.toolchain_status():
   assert row["state"]=="apk_ready"
   with sqlite3.connect(memory) as db:a=json.loads(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1").fetchone()[0])
   raw=call("chat_app_archive069",{"id":row["id"],"apk":False})[1];assert call("chat_app_archive069",{"id":row["id"],"apk":True})==(200,doc.verified_apk(raw,a))
  else:assert row["state"]=="source_ready"
  assert not list(project.iterdir())
  call("close",{});p.communicate(timeout=10);assert p.returncode==0
  print("PASS actual localhost import auth/stale/tamper/exact ZIP and "+("real local APK" if doc.toolchain_status() else "source-only")+". Not native browser proof.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
