"""Authenticated localhost actual ZIP download, scope and bytes proof."""
import os,sys,subprocess,tempfile,json,urllib.request,urllib.parse,urllib.error,sqlite3
from pathlib import Path
from contextlib import closing
from local_bundle_fixture069 import *
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for n,v in FILES.items():p=project/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
 mem=d/'memory.sqlite';proc=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18081','--memory',str(mem),'--no-browser','--photo-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':td,'USERPROFILE':td})
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1];u=urllib.parse.urlsplit(addr);base=f"{u.scheme}://{u.netloc}";token=u.fragment;assert u.hostname=="127.0.0.1"
  def call(action,data,auth=True):
   headers={"Content-Type":"application/json"}
   if auth:headers["X-Agent-Token"]=token
   req=urllib.request.Request(base+"/api/"+action,data=json.dumps(data,ensure_ascii=False).encode(),headers=headers,method="POST")
   with urllib.request.urlopen(req,timeout=60) as r:return r.read()
  def send(q):return next(x["result"] for x in (json.loads(line) for line in call('chat_stream',{"text":q}).decode().splitlines() if line.strip()) if "result" in x)
  def save(r,paths,files):
   mid=r["history"][-1]["local_bundle069"]["id"];raw=call("chat_archive",{"id":mid})
   with closing(sqlite3.connect(mem)) as db,closing(db.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(mid,))) as rows:a=json.loads(rows.fetchone()[0])
   check(raw,a,paths,files);return mid,raw
  send(PRE);assert "local_bundle069" not in send(MIXED)["history"][-1];(project/"Config.json").write_bytes(MUTATION);files={**FILES,"Config.json":MUTATION}
  mid,raw=save(send(PACK),["Dane.csv","Config.json"],files)
  save(send(EXPLICIT),["Obraz.png","folder/Notatka ze spacja.txt"],files)
  assert call("chat_archive",{"id":mid})==raw
  try:call("chat_archive",{"id":mid},False);raise AssertionError("unauthorized worked")
  except urllib.error.HTTPError as e:assert e.code in (401,403),e.code
  send("Zmień temat")
  try:call("chat_archive",{"id":mid});raise AssertionError("reset download worked")
  except urllib.error.HTTPError as e:assert e.code==400,e.code
  assert {x.relative_to(project).as_posix():x.read_bytes() for x in project.rglob("*") if x.is_file()}==files
  call("close",{});proc.communicate(timeout=10);assert proc.returncode==0
  print("PASS authenticated actual localhost two verified ZIP downloads, exact bytes and selected scope, historical retained, unauthorized/reset denied, originals unchanged.")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
