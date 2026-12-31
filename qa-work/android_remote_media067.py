"""Actual Android saved run, real loopback binary transport and persisted media."""
import os,time,json,threading,hashlib,sys,xml.etree.ElementTree as ET
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from android_controls import adb,node,tap,capture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from remote_media_fixture067 import fixture
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39867;calls=[];valid=[False]
archive,preview,_,_=fixture()
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  calls.append(("GET",self.path))
  if self.path=="/repos/Example/Workshop":body={"full_name":"Example/Workshop","default_branch":"main","private":True}
  elif self.path=="/repos/Example/Workshop/actions/runs/733":body={"id":733,"status":"completed","conclusion":"success","workflow_id":12,"head_branch":"local-agent/1111111111111111"}
  elif self.path=="/repos/Example/Workshop/actions/runs/733/artifacts?per_page=25":body={"artifacts":[{"id":52,"name":"blender-model","size_in_bytes":len(archive),"expired":False}]}
  elif self.path=="/repos/Example/Workshop/actions/artifacts/52/zip":
   raw=archive if valid[0] else b"corrupt"
   self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw);return
  else:self.send_error(404);return
  raw=json.dumps(body).encode();self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
 def do_POST(self):calls.append(("POST",self.path));self.send_error(403)
def private(*a):return adb("shell","run-as",pkg,*a)
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
def read_file(name):return adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name,timeout=40)
server=HTTPServer(("127.0.0.1",port),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-remote-media067")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("QA warsztat gotowy")
 tap(node("Sprawdź wynik teraz"));node("Ponawiam odczyt wyniku")
 assert prefs().find("string[@name='chat_run']").text=="733";capture("remote067-corrupt-held")
 valid[0]=True
 tap(node("Sprawdź wynik teraz"));node("Gotowe. Oto podgląd i plik modelu 3D.")
 state=prefs();assert state.find("string[@name='chat_run']") is None
 rows=json.loads(state.find("string[@name='chat_history']").text)
 row=next(x for x in rows if "Gotowe. Oto podgląd i plik modelu 3D." in x.get("content",""))
 assert "preview" not in row and "model_archive" not in row
 assert row["archive"]==hashlib.sha256(archive).hexdigest()+".zip" and row["image"]==hashlib.sha256(preview).hexdigest()+".png"
 assert read_file(row["archive"])==archive and read_file(row["image"])==preview
 node("Zapisz model 3D (ZIP)");capture("remote067-exact-result")
 assert calls.count(("GET","/repos/Example/Workshop/actions/artifacts/52/zip"))==2,calls
 assert all(m=="GET" for m,_ in calls)
 print("PASS actual Android remote binary UI: bad archive held same run, valid retry one exact persisted",len(archive),"bytes, SHA",hashlib.sha256(archive).hexdigest(),"and exact preview; no POST")
except BaseException:
 Path("result/remote067-crash.txt").write_bytes(adb("logcat","-d","-b","crash"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-remote-media067")
 adb("reverse","--remove","tcp:"+str(port));server.shutdown();server.server_close();t.join()
