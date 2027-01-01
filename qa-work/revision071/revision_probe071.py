"""Actual stage10 browser review owner and local HTTP, baseline vs isolated typed adapter."""
import http.server,http.client,threading,hashlib,json
from unittest.mock import patch
from types import SimpleNamespace
import public_web,turn_ceiling071 as ceiling
from browser_review_gui071 import ReviewSession
from browser_session066 import Browser066
from public_evidence070 import digest
from locked_revision_cases071 import CASES
class Fixture(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  k=(self.headers.get('Host'),self.path);self.server.trace.append(k);assert not self.headers.get('Cookie') and not self.headers.get('Authorization');body=self.server.pages.get(k)
  if body is None:self.send_error(404);return
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.send_header('Connection','close');self.end_headers();self.wfile.write(body)
 def log_message(self,*a):pass
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port,timeout):super().__init__('127.0.0.1',port,timeout=timeout);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
class Harness:
 def __enter__(self):
  self.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fixture);self.server.trace=[];self.server.pages={};self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();self.t=patch.multiple(public_web,pinned_ip=lambda h:'93.184.216.34',PinnedHTTPS=lambda h,ip,timeout:Pinned(h,self.server.server_port,timeout));self.t.start();self.now=1000;return self
 def __exit__(self,*_):
  self.t.stop();self.server.shutdown();self.server.server_close();self.thread.join()
 def open_pair(self,c):
  self.server.trace=[];self.now=1000;s=SimpleNamespace(chat=SimpleNamespace(pilot_owner_epoch070=1,project_key=lambda:'fixture-project'),browser066=Browser066());r=ReviewSession(s,s.browser066);s.browser066=r;r.now=lambda:self.now;self.state=s;self.r=r;k=public_web.validate(c.url);self.server.pages={k:c.before};old=r.open(c.url)['entry'];p=r.offer_pin(old['id'],explicit_event=True);pins=r.approve_pin(p['token'],p['display_sha'],explicit_event=True);assert len(pins)==1;pin=pins[0];self.now+=100;self.server.pages[k]=c.after;new=r.open(c.url)['entry'];assert self.server.trace==[k,k];return r,pin,new
 def baseline(self,r,pin,new,c):
  attempts=[]
  for f in (lambda:r.offer_pin(new['id'],explicit_event=True),lambda:r.offer_compare((pin['receipt_id'],digest(r.current['capture070'])),c.question,c.criteria,explicit_event=True)):
   try:f();attempts.append('unexpected_allowed')
   except ValueError:attempts.append('held')
  assert attempts==['held','held'] and len(self.server.trace)==2;return attempts
if __name__=='__main__':
 with Harness() as h:
  for c in CASES:
   r,pin,new=h.open_pair(c);print(json.dumps({'id':c.id,'baseline':h.baseline(r,pin,new,c),'trace':h.server.trace,'old_receipt':pin['receipt_id'],'new_receipt':digest(r.current['capture070'])},ensure_ascii=False))
