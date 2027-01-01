"""Synthetic process, actual local HTTP, injected pressure telemetry: optional advisory never cold-starts."""
import sys,tempfile,pathlib,subprocess,threading,json,os
from types import SimpleNamespace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from agent import LocalModel
from managed_engine import ManagedEngine
from collection_advisory_cases071 import COL_TEXT,collection,SELECTED
import program_advisory071 as advisory
hits=[];samples=[]
class Owned(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def do_GET(self):
  assert self.path=='/health';self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
 def do_POST(self):
  hits.append(self.path);body=json.loads(self.rfile.read(int(self.headers['Content-Length'])));assert body['messages'][1]['content']==COL_TEXT
  raw=json.dumps({'name':'final','arguments':{'text':json.dumps(collection(),ensure_ascii=False)}});res=json.dumps({'choices':[{'finish_reason':'stop','message':{'content':raw}}]}).encode();self.send_response(200);self.send_header('Content-Length',str(len(res)));self.end_headers();self.wfile.write(res)
server=ThreadingHTTPServer(('127.0.0.1',0),Owned);th=threading.Thread(target=server.serve_forever);th.start()
try:
 with tempfile.TemporaryDirectory() as td:
  model=pathlib.Path(td)/'synthetic.gguf';model.write_bytes(b'not a model');telemetry=[128*1024**2];children=[]
  def pressure():samples.append(telemetry[0]);return samples[-1]
  def forbidden_spawn(*a,**k):raise AssertionError('optional advisory tried cold model launch')
  def manager():
   p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(30)']);children.append(p)
   m=ManagedEngine(sys.executable,model,ram=pressure,spawn=forbidden_spawn);m.proc=p;m.client=LocalModel(server.server_port);m.active=m.preferred;m._active_endpoint067=(server.server_port,'synthetic-test-key');return m,p
  def propose(m):return advisory.propose(SimpleNamespace(agent=SimpleNamespace(model=m)),'collection',COL_TEXT,SELECTED['collection'])
  m,p=manager()
  try:
   # ManagedEngine canonically resolves its selected path at construction.
   # Windows TEMP can use a short path alias; compare the exact selected
   # canonical path captured before admission and independently same file.
   selected=m.preferred
   assert selected==model.resolve(strict=True) and selected.samefile(model)
   original_bytes=model.read_bytes()
   result=propose(m)
   checks={'no_advisory':result is None,'samples_two':len(samples)==2,'no_POST':not hits,'owned_reaped':p.poll() is not None,'manager_cleared':m.proc is None,'selected_unchanged':m.preferred==selected,'selected_same_file':m.preferred.samefile(model),'original_unchanged':model.read_bytes()==original_bytes,'use_zero':m.use_serial==0}
   print('WARM_PRESSURE071',json.dumps({'checks':checks,'sample_count':len(samples),'post_count':len(hits),'child_exit':p.poll(),'use_serial':m.use_serial,'input_path_alias':selected!=model},sort_keys=True),flush=True)
   assert all(checks.values()),checks
   assert propose(m) is None and len(samples)==2 and not hits  # no restart after pressure or absent engine
   telemetry[0]=4*1024**3;m,p=manager();a=propose(m);assert a and a[0]==collection()['graph'] and len(hits)==1 and len(samples)==3 and m.use_serial==1 and p.poll() is None
   m.stop();assert p.poll() is not None
   m,p=manager();owner=m.proc;client=m.client
   m.preflight_warm_pressure069=lambda: setattr(m,'client',LocalModel(server.server_port)) # simulate owner changed between checks
   assert propose(m) is None and len(hits)==1 and m.use_serial==0 and m.proc is owner and m.client is not client
   m.stop();assert p.poll() is not None
   print('PASS optional advisory actual local POST only after normal warm RAM gate; two 128MiB synthetic samples reap exact old child, no cold restart, owner mutation held, normal use counted; no real inference')
  finally:
   for p in children:
    if p.poll() is None:p.terminate();p.wait(timeout=5)
finally:server.shutdown();server.server_close();th.join()
