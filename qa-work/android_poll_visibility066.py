"""Actual Android lifecycle + loopback network. No GitHub writes/dispatch."""
import os,time,json,threading,xml.etree.ElementTree as ET
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from android_controls import adb,node,capture
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39863;calls=[];mode=["queued"]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  calls.append(("GET",self.path))
  if self.path=="/repos/Example/Workshop":body={"full_name":"Example/Workshop","default_branch":"main","private":True};status=200
  elif self.path=="/repos/Example/Workshop/actions/runs/733":
   m=mode[0];body={"id":733,"status":"completed" if m=="failed" else "queued","conclusion":"failure" if m=="failed" else None,"workflow_id":12,"head_branch":"local-agent/1111111111111111"};status=503 if m=="offline" else 200
  else:body={};status=404
  b=json.dumps(body).encode();self.send_response(status);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
 def do_POST(self):calls.append(("POST",self.path));self.send_error(403)
def private(*a):return adb("shell","run-as",pkg,*a)
def reads():return calls.count(("GET","/repos/Example/Workshop/actions/runs/733"))
def await_reads(n):
 until=time.monotonic()+15
 while reads()<n and time.monotonic()<until:time.sleep(.15)
 assert reads()==n,calls
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
def focus():
 state=adb("shell","dumpsys","activity","activities").decode(errors="replace")
 return next((line for line in state.splitlines() if "mResumedActivity:" in line or "topResumedActivity=" in line),"")
def hide(pid):
 adb("shell","input","keyevent","KEYCODE_HOME")
 until=time.monotonic()+10
 while pkg in focus() and time.monotonic()<until:time.sleep(.2)
 assert pkg not in focus() and focus(),focus()
 assert adb("shell","pidof",pkg).strip()==pid
def show(pid):
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity")
 node("Bob AI")
 assert adb("shell","pidof",pkg).strip()==pid and pkg in focus(),focus()
server=HTTPServer(("127.0.0.1",port),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-poll-visibility066")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity")
 node("QA warsztat gotowy");pid=adb("shell","pidof",pkg).strip();assert pid
 assert prefs().find("string[@name='chat_run']").text=="733"
 hide(pid);before=reads()
 time.sleep(32);assert reads()==before,calls
 assert prefs().find("string[@name='chat_run']").text=="733"
 mode[0]="offline";show(pid);await_reads(before+1)
 node("Nie odczytano stanu GitHuba");capture("pollvisibility066-offline")
 hide(pid);assert prefs().find("string[@name='chat_run']").text=="733"
 mode[0]="failed";show(pid);await_reads(before+2)
 node("Zadanie nie zakończyło się sukcesem")
 rows=json.loads(prefs().find("string[@name='chat_history']").text)
 assert sum("Zadanie nie zakończyło się sukcesem" in row.get("content","") for row in rows)==1
 assert prefs().find("string[@name='chat_run']") is None
 assert all(m=="GET" for m,_ in calls)
 capture("pollvisibility066-completed")
 print("PASS Android: 32s background=0 status reads; foreground +1 read 503 retains exact ID, next resume +1 same ID and one completion; 0 POST",calls)
except BaseException:
 Path("result/pollvisibility066-logcat.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main","-b","system"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-poll-visibility066")
 adb("reverse","--remove","tcp:"+str(port));server.shutdown();server.server_close();t.join()
