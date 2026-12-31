"""Actual Android chat window + production request guard over synthetic loopback."""
import os,time,json,threading,hashlib,xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler,HTTPServer
from android_controls import adb,capture,node,send_text,last_turn
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39861
calls=[];current=[""]
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_POST(self):
  assert self.headers.get("Authorization")=="Bearer qa-structured"
  body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
  calls.append((self.path,body))
  if self.path=="/apply-template":
   prompt=body["messages"][0]["content"];current[0]=prompt
   assert prompt.endswith("\nvalue = 1\n")
   response={"prompt":prompt}
  elif self.path=="/tokenize":
   assert body["content"]==current[0] and body["parse_special"] and body["add_special"]
   response={"tokens":[1]*(2000 if "large" in current[0] else 20)}
  else:
   assert self.path=="/v1/chat/completions" and body["messages"][0]["content"]==current[0]
   response={"choices":[{"finish_reason":"length" if "partial" in current[0] else "stop","message":{"content":"{\"text\":\"value = 5\\n\"}"}}]}
  raw=json.dumps(response).encode()
  self.send_response(200);self.send_header("Content-Length",str(len(raw)));self.end_headers();self.wfile.write(raw)
def private(*args):return adb("shell","run-as",pkg,*args)
def profile():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 r=ET.fromstring(raw);n=r.find("string[@name='selected_model']")
 return n.text if n is not None else None
server=HTTPServer(("127.0.0.1",port),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg)
 private("mkdir","-p","files")
 private("touch","files/qa-structuredcontext066")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 before=profile()
 send_text("QA structured large");node("Nie wysłałem uciętego kodu")
 last_turn("Nie wysłałem uciętego kodu","QA structured large")
 assert [x[0] for x in calls]==["/apply-template","/tokenize"]
 capture("structured066-too-large")
 calls.clear()
 send_text("QA structured partial");node("Nie przyjmuję niepełnego wyniku")
 last_turn("Nie przyjmuję niepełnego wyniku","QA structured partial")
 assert [x[0] for x in calls]==["/apply-template","/tokenize","/v1/chat/completions"]
 capture("structured066-partial")
 calls.clear()
 send_text("QA structured valid");node("QA gotowy wynik")
 last_turn("QA gotowy wynik","QA structured valid")
 assert [x[0] for x in calls]==["/apply-template","/tokenize","/v1/chat/completions"]
 assert profile()==before
 capture("structured066-recovery")
 print("PASS Android actual chat request: over budget sent tokenizer only; partial valid JSON refused; next full response accepted; selected model profile preserved.")
finally:
 private("rm","-f","files/qa-structuredcontext066")
 adb("reverse","--remove","tcp:"+str(port))
 server.shutdown();server.server_close();t.join()
