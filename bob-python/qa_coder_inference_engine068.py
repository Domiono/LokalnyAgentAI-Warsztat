"""Synthetic local engine protocol only; real owned child, blocking completion."""
import json,sys,time,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
root=Path(os.environ['BOB_QA_ROOT']);args=sys.argv[1:]
def opt(name):return args[args.index(name)+1]
port=int(opt('--port'));key=opt('--api-key');role=Path(opt('-m')).name;coder=role=='qwen-coder-3b.gguf'
def log(path):
 with (root/'requests.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps({'pid':os.getpid(),'role':role,'path':path})+'\n')
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,status,data):
  b=json.dumps(data,ensure_ascii=False).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
 def allowed(self):return self.headers.get('Authorization')=='Bearer '+key
 def do_GET(self):self.reply(200,{'status':'ok'}) if self.allowed() and self.path=='/health' else self.reply(403,{})
 def do_POST(self):
  if not self.allowed():self.reply(403,{});return
  body=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
  if self.path=='/apply-template':return self.reply(200,{'prompt':json.dumps(body['messages'],ensure_ascii=False)})
  if self.path=='/tokenize':return self.reply(200,{'tokens':[1]*60})
  if self.path!='/v1/chat/completions':return self.reply(404,{})
  log('completion')
  if coder and not (root/'allow-code').exists():
   (root/'blocked-coder').write_text(str(os.getpid()));time.sleep(120)
  text=json.dumps({'text':'def label(name):\n    return name.lower()\n'}) if coder else 'QA gotowa odpowiedź rozmowy.'
  self.reply(200,{'choices':[{'finish_reason':'stop','message':{'content':text}}]})
HTTPServer(('127.0.0.1',port),Handler).serve_forever()
