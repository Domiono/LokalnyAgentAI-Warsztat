"""Synthetic loopback HTTP actual LocalModel request: explicit offline advisory cannot follow a redirect."""
import json,threading,os
from types import SimpleNamespace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from agent import LocalModel
from collection_advisory_cases071 import COL_TEXT,collection,SELECTED
import program_advisory071 as advisory
from turn_ceiling071 import permits,Effect,scope,Mode
class Quiet(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,code,body):
  b=json.dumps(body).encode();self.send_response(code);self.send_header('Content-type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
class Foreign(Quiet):
 def do_POST(self):
  hits.append('foreign');self.reply(500,{})
class Owned(Quiet):
 def do_GET(self):
  assert self.path=='/health';self.reply(200,{})
 def do_POST(self):
  assert self.path=='/v1/chat/completions';body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));hits.append('own')
  assert body['messages'][1]['content']==COL_TEXT
  if redirect[0]:self.send_response(307);self.send_header('Location',f'http://127.0.0.1:{foreign.server_port}/v1/chat/completions');self.send_header('Content-Length','0');self.end_headers();return
  raw=json.dumps({'name':'final','arguments':{'text':json.dumps(collection(),ensure_ascii=False)}});self.reply(200,{'choices':[{'finish_reason':'stop','message':{'content':raw}}]})
hits=[];redirect=[False];foreign=ThreadingHTTPServer(('127.0.0.1',0),Foreign);own=ThreadingHTTPServer(('127.0.0.1',0),Owned);ts=[]
try:
 for s in (own,foreign):
  t=threading.Thread(target=s.serve_forever,daemon=True);t.start();ts.append(t)
 state=SimpleNamespace(agent=SimpleNamespace(model=LocalModel(own.server_port)))
 assert permits(Effect.REMOTE);a=advisory.propose(state,'collection',COL_TEXT,SELECTED['collection']);assert a and a[0]==collection()['graph'] and hits==['own'];assert permits(Effect.REMOTE)
 redirect[0]=True;assert advisory.propose(state,'collection',COL_TEXT,SELECTED['collection']) is None;assert hits==['own','own'];assert permits(Effect.REMOTE)
 with scope(Mode.LOCAL_ONLY):
  assert advisory.propose(state,'collection',COL_TEXT,SELECTED['collection']) is None and not permits(Effect.REMOTE)
 assert hits==['own','own','own'] and permits(Effect.REMOTE)
 print('PASS actual LocalModel loopback synthetic advisory, standard-to-local nested scope, exact owned endpoint, redirect foreign loopback zero GET/POST, original scope restored; no real inference')
finally:
 for s in (own,foreign):s.shutdown();s.server_close()
 for t in ts:t.join(2)
