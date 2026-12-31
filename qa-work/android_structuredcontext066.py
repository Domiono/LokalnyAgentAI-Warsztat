"""Actual Android chat window + production request guard over synthetic loopback."""
import os,time,json,threading,hashlib,xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler,HTTPServer
from android_perf_evidence066 import start,submit,evidence,check_alive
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
def profile_before():
 # This file was created by the actual launched Activity, reading just the
 # two real SharedPreferences keys without writing either. No shell quoting.
 import json
 raw=adb("exec-out","run-as",pkg,"cat","files/qa-structured-profile-before066.json")
 try:r=json.loads(raw)
 except ValueError as exc:raise AssertionError(f"Missing/malformed synthetic initial snapshot: {raw[:120]!r}") from exc
 assert isinstance(r,dict) and set(r)<= { "selected_model", "use7b" }
 if "selected_model" in r:assert type(r["selected_model"]) is str
 if "use7b" in r:assert type(r["use7b"]) is bool
 return (("present",r["selected_model"]) if "selected_model" in r else None,("present","true" if r["use7b"] else "false") if "use7b" in r else None)
def profile_after():
 # After actual chat history is persisted, independently read actual XML
 # through the same direct cat used by last_turn. Absence now is a failure.
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 r=ET.fromstring(raw);assert r.tag=="map"
 selected=r.findall("./*[@name='selected_model']")
 legacy=r.findall("./*[@name='use7b']")
 assert len(selected)<=1 and len(legacy)<=1
 if selected:assert selected[0].tag=="string"
 if legacy:assert legacy[0].tag=="boolean" and legacy[0].get("value") in ("true","false")
 return (("present",selected[0].text or "") if selected else None,("present",legacy[0].get("value")) if legacy else None)
server=HTTPServer(("127.0.0.1",port),Handler);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg)
 private("mkdir","-p","files")
 private("touch","files/qa-structuredcontext066")
 private("rm","-f","files/qa-structured-profile-before066.json")
 expected_pid=start()
 before=profile_before()
 submit("QA structured large",expected_pid);node("Nie wysłałem uciętego kodu")
 last_turn("Nie wysłałem uciętego kodu","QA structured large")
 assert [x[0] for x in calls]==["/apply-template","/tokenize"]
 capture("structured066-too-large")
 calls.clear()
 submit("QA structured partial",expected_pid);node("Nie przyjmuję niepełnego wyniku")
 last_turn("Nie przyjmuję niepełnego wyniku","QA structured partial")
 assert [x[0] for x in calls]==["/apply-template","/tokenize","/v1/chat/completions"]
 capture("structured066-partial")
 calls.clear()
 submit("QA structured valid",expected_pid);node("QA gotowy wynik")
 last_turn("QA gotowy wynik","QA structured valid")
 assert [x[0] for x in calls]==["/apply-template","/tokenize","/v1/chat/completions"]
 assert profile_after()==before
 capture("structured066-recovery")
 print("PASS Android actual chat request: over budget sent tokenizer only; partial valid JSON refused; next full response accepted; selected model profile preserved.")
except BaseException:
 evidence("failed-before-cleanup")
 raise
finally:
 private("rm","-f","files/qa-structuredcontext066","files/qa-structured-profile-before066.json")
 adb("reverse","--remove","tcp:"+str(port))
 server.shutdown();server.server_close();t.join()
