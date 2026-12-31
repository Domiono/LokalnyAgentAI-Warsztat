"""Disposable deterministic protocol fixture, NOT model inference."""
import json,sys,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
args=sys.argv[1:]
def arg(k):return args[args.index(k)+1]
port=int(arg("--port"));key=arg("--api-key");trace=Path(os.environ["BOB_QA_TRACE"])
def event(path,body):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps({"path":path,"body":body})+"\n")
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,status,data):
  val=json.dumps(data,ensure_ascii=False).encode()
  self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(val)));self.end_headers();self.wfile.write(val)
 def allowed(self):return self.headers.get("Authorization")=="Bearer "+key
 def do_GET(self):self.reply(200,{"status":"ok"}) if self.allowed() and self.path=="/health" else self.reply(403,{})
 def do_POST(self):
  if not self.allowed():self.reply(403,{});return
  body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
  event(self.path,body)
  if self.path=="/apply-template":
   self.reply(200,{"prompt":json.dumps(body["messages"],ensure_ascii=False)});return
  if self.path=="/tokenize":
   self.reply(200,{"tokens":[1]*(2000 if "QA_LARGE_SOURCE" in body["content"] else 60)});return
  if self.path=="/v1/chat/completions":
   content=json.dumps(body["messages"],ensure_ascii=False)
   if "QA_LARGE_SOURCE" in content:raise AssertionError("Oversized generation was sent")
   answer=json.dumps({"text":'def greet():\n    return "nowy"\n'})
   self.reply(200,{"choices":[{"finish_reason":"length" if "QA_PARTIAL_SOURCE" in content else "stop","message":{"content":answer}}]});return
  self.reply(404,{})
HTTPServer(("127.0.0.1",port),Handler).serve_forever()
