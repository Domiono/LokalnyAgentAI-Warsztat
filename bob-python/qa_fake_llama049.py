"""Test-only protocol endpoint. No real inference, no project access."""
import sys,json,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
args=sys.argv[1:]
def arg(name):return args[args.index(name)+1]
port=int(arg("--port"));key=arg("--api-key");model=Path(arg("-m")).name
trace=Path(os.environ["BOB_QA_TRACE"])
def event(kind):
    with trace.open("a",encoding="utf-8") as f:f.write(json.dumps({"event":kind,"pid":os.getpid(),"model":model})+"\n")
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,status,data):
    val=json.dumps(data,ensure_ascii=False).encode()
    self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(val)));self.end_headers();self.wfile.write(val)
 def allowed(self):return self.headers.get("Authorization")=="Bearer "+key
 def do_GET(self):
    self.reply(200,{"status":"ok"}) if self.allowed() and self.path=="/health" else self.reply(403,{})
 def do_POST(self):
    if not self.allowed() or self.path not in ("/v1/chat/completions","/apply-template","/tokenize"):self.reply(403,{});return
    p=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
    if self.path=="/apply-template":
      self.reply(200,{"prompt":"QA synthetic "+json.dumps(p.get("messages",[]),ensure_ascii=False)});return
    if self.path=="/tokenize":
      self.reply(200,{"tokens":[1]*max(1,(len(p.get("content","").encode("utf-8"))+2)//3)});return
    schema=p.get("response_format",{}).get("schema",{}).get("properties",{})
    if schema and model!="qwen3-4b-code.gguf":self.reply(400,{"error":"wrong profile"});return
    if not schema and model=="qwen3-4b-code.gguf":self.reply(400,{"error":"wrong profile"});return
    if schema:
      if "path" in schema:out={"path":"vehicle_controller.gd","reason":"QA synthetic"}
      elif "action" in schema:out={"action":"repair","line":7,"cause":"Brak hamowania po zwolnieniu gazu.","fix":"Zbliż speed do zera."}
      elif "text" in schema:
       from coding_case047 import SOURCE
       out={"text":SOURCE.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)")}
      else:self.reply(400,{"error":"unexpected schema"});return
      value=json.dumps(out,ensure_ascii=False)
    else:value="QA-ROZMOWA: Bielik dziala."
    event("request");self.reply(200,{"choices":[{"finish_reason":"stop","message":{"content":value}}]})
if model=="qwen3-4b-code.gguf":
    assert arg("--reasoning")=="off" and arg("-c")=="3072" and arg("-b")=="128" and arg("-ub")=="128"
event("start")
HTTPServer(("127.0.0.1",port),Handler).serve_forever()
