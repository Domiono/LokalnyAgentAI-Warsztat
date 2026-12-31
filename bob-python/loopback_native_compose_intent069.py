"""Actual local GUI HTTP streaming, source and real APK binary from natural schema."""
import os,sys,subprocess,tempfile,json,sqlite3,urllib.request,urllib.parse,urllib.error,zipfile,io
from pathlib import Path
import native_composed_form069 as app
from native_compose_intent_fixture069 import ASK,FIELDS,FORMULA,DIRECT,A,B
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
  def download(r,apk=False):
   row=r["history"][-1]["app_archive069"];assert row["app_type"]=="compose"
   return call("chat_app_archive069",{"id":row["id"],"apk":apk})
  ask=send(ASK);assert "Jakie pola" in ask["answer"] and "app_archive069" not in ask["history"][-1]
  pending=send(FIELDS);assert "Jak ma się nazywać wynik" in pending["answer"] and "app_archive069" not in pending["history"][-1]
  r=send(FORMULA);code,source=download(r);assert code==200 and app.source_spec(source)==A
  assert download(r,True)[0]==400
  assert call("chat_app_archive069",{"id":r["history"][-1]["app_archive069"]["id"],"apk":False},False)[0]==403
  info=send("ale możesz przygotować apk?");assert info["history"][-1]["app_archive069"]["state"]=="source_ready"
  first=send("Przygotuj APK");second=send(DIRECT)
  for r,fields in ((first,A),(second,B)):
   code,raw=download(r);assert code==200
   if app.toolchain_status():
    assert r["history"][-1]["app_archive069"]["state"]=="apk_ready";status,apk=download(r,True);assert status==200
    with zipfile.ZipFile(io.BytesIO(apk)) as z:assert json.loads(z.read("assets/spec.json"))==fields
   else:assert app.source_spec(raw)==fields
  assert not list(project.iterdir());call("close",{});p.communicate(timeout=10);assert p.returncode==0
  print("PASS actual localhost natural composed-form source/binary authorization and two distinct "+("real APKs" if app.toolchain_status() else "source ZIPs")+". Not native browser proof.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
