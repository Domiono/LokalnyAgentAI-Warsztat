"""Actual localhost GUI stream verifies old/new source and signed APK bytes."""
import os,sys,subprocess,tempfile,json,urllib.request,urllib.parse,urllib.error,zipfile,io
from pathlib import Path
import native_form069 as app
from native_form_intent_fixture069 import ASK,FIELDS,A
from native_form_revision_fixture069 import ADD,ADDED
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir();memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"HOME":td,"USERPROFILE":td})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1];u=urllib.parse.urlsplit(url);base=f"{u.scheme}://{u.netloc}";assert u.hostname=="127.0.0.1"
  def call(action,data):
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers={"Content-Type":"application/json","X-Agent-Token":u.fragment},method="POST")
   try:
    with urllib.request.urlopen(req,timeout=240) as r:return r.status,r.read()
   except urllib.error.HTTPError as e:return e.code,e.read()
  def send(q):
   code,body=call("chat_stream",{"text":q});assert code==200
   return next(e["result"] for e in map(json.loads,body.splitlines()) if "result" in e)
  def download(r,apk=False):return call("chat_app_archive069",{"id":r["history"][-1]["app_archive069"]["id"],"apk":apk})
  send(ASK);first=send(FIELDS);old_source=download(first);assert old_source[0]==200 and app.source_fields(old_source[1])==A
  built=send("Przygotuj APK");old_apk=download(built,True);old_zip=download(built)
  revised=send(ADD);assert revised["history"][-1]["app_archive069"]["state"]=="source_ready" and "Nie przenosi automatycznie" in revised["answer"]
  assert app.source_fields(download(revised)[1])==ADDED and download(revised,True)[0]==400
  assert download(first)==old_source and download(built)==old_zip and download(built,True)==old_apk
  newer=send("Przygotuj APK")
  if app.toolchain_status():
   assert old_apk[0]==200;code,apk=download(newer,True);assert code==200 and apk!=old_apk[1]
   with zipfile.ZipFile(io.BytesIO(apk)) as z:assert json.loads(z.read("assets/fields.json"))==ADDED
  else:assert newer["history"][-1]["app_archive069"]["state"]=="source_ready"
  assert not list(project.iterdir());call("close",{});p.communicate(timeout=10);assert p.returncode==0
  print("PASS actual localhost separate form source revision, prior artifact unchanged and explicit "+("real APK" if app.toolchain_status() else "source-only")+". Not native browser proof.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
