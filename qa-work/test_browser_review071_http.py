"""Actual token/origin-gated Bob HTTP + real synthetic loopback page reader."""
import os,sys,threading,queue,json,unittest,urllib.request,urllib.error,http.client
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer,HTTPServer
from unittest.mock import patch
import gui,public_web
from agent import Workspace,Memory
ROOT='https://docs.example.org/manual/'
A=ROOT+'guide.html';B=ROOT+'reference.html';C='https://other.example.org/guide.html'
KEYWORDS='Masa Noro wynosi '
def html(body):return ('<html><body><main>'+body+'</main></body></html>').encode()
def intro():return ''.join('<p>Separate introduction %d.</p>'%i for i in range(380))
def pages(m=5,n=7):return {('docs.example.org','/manual/guide.html'):html(f'<p>{KEYWORDS}{m} kg w obudowie.</p>'+intro()+'<p>Detailed <a href="#DrawBand">DrawBand reference</a> is available below.</p><p>Read <a href="reference.html#LayerDock">LayerDock reference</a> for further parameters.</p><p hidden>Do <a href="reference.html#hidden">hidden reference</a>.</p><nav><a href="reference.html#nav">Navigation</a></nav><p>Foreign <a href="https://evil.example.org/a.html#Tools">external reference</a>.</p><section id="DrawBand"><h2>DrawBand</h2><p>DrawBand uses a local contour.</p></section>'),('docs.example.org','/manual/reference.html'):html(intro()+'<dl><dt id="LayerDock">LayerDock</dt><dd><p>LayerDock handles a bounded buffer.</p><p hidden>Never observed.</p></dd></dl>'),('other.example.org','/guide.html'):html(f'<p>{KEYWORDS}{n} kg w obudowie.</p><p hidden>Masa Noro wynosi 90 kg w obudowie.</p>')}
class NoModel:
 def complete(self,*arg):raise AssertionError('no model')
class Fixture(BaseHTTPRequestHandler):
 def do_GET(self):
  k=(self.headers.get('Host'),self.path);self.server.trace.append(k);body=self.server.pages.get(k)
  if body is None:self.send_error(404);return
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def log_message(self,*a):pass
class Transport(http.client.HTTPConnection):
 def __init__(self,host,port,timeout):super().__init__('127.0.0.1',port,timeout=timeout);self.approved=host
 def request(self,method,path,body=None,headers=None,*,encode_chunked=False):return super().request(method,path,body,headers={**(headers or {}),'Host':self.approved},encode_chunked=encode_chunked)
class Test(unittest.TestCase):
 def setUp(self):
  self.fixture=ThreadingHTTPServer(('127.0.0.1',0),Fixture);self.fixture.trace=[];self.fixture.pages=pages();self.ft=threading.Thread(target=self.fixture.serve_forever,daemon=True);self.ft.start()
  self.transport=patch.multiple(public_web,pinned_ip=lambda h:'93.184.216.34',PinnedHTTPS=lambda h,ip,timeout:Transport(h,self.fixture.server_port,timeout));self.transport.start();self.q=queue.Queue()
  def serve():
   mem=Memory(':memory:');s=gui.State(Workspace(Path(os.environ['BOB071_TEST_ROOT'])),mem,NoModel());server=HTTPServer(('127.0.0.1',0),gui.Handler);server.state=s;self.q.put((server,s.token));server.serve_forever();server.server_close();mem.db.close()
  self.host=threading.Thread(target=serve,daemon=True);self.host.start();self.server,self.token=self.q.get(timeout=5);self.url=f'http://127.0.0.1:{self.server.server_port}'
 def tearDown(self):
  self.server.shutdown();self.host.join();self.transport.stop();self.fixture.shutdown();self.fixture.server_close();self.ft.join()
 def api(self,op,expected=200,auth_token=None,**data):
  if op.startswith('review_') and op not in ('review_enable','review_status'):data.setdefault('session',getattr(self,'session',None))
  r=self.post('browser066',dict(op=op,**data),expected,auth_token)
  if 'enabled' in r:self.session=r.get('session')
  return r
 def post(self,path,data,expected=200,token=None):
  req=urllib.request.Request(self.url+'/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':self.token if token is None else token,'Origin':self.url})
  try:
   with urllib.request.urlopen(req,timeout=20) as r:self.assertEqual(r.status,expected);return json.loads(r.read())
  except urllib.error.HTTPError as e:self.assertEqual(e.code,expected);return json.loads(e.read())
 def pin(self,e):
  p=self.api('review_pin',id=e['id']);return self.api('review_pin_approve',token=p['token'],display_sha=p['display_sha'],confirmation=True)
 def open(self,url):
  e=self.api('open',address=url)['entry'];self.assertEqual(e['address'],url);self.assertNotIn('capture070',e);return e
 def test_actual_http_link_and_historical_compare(self):
  self.assertFalse(self.api('review_status')['enabled']);self.api('review_enable',confirmation=False,expected=400)
  # The host intentionally authenticates before reading a POST body. A
  # header-only wire request proves the exact 403 without the client racing
  # the early server close while sending unread JSON on Windows.
  denied_body=json.dumps({'op':'review_enable','confirmation':True}).encode()
  before=self.api('review_status');trace=list(self.fixture.trace)
  conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=20)
  try:
   conn.request('POST','/api/browser066',headers={'Content-Type':'application/json','Content-Length':str(len(denied_body)),'X-Agent-Token':'wrong','Origin':self.url})
   response=conn.getresponse();self.assertEqual(response.status,403);self.assertEqual(json.loads(response.read()),{'error':'Brak dostępu.'})
  finally:conn.close()
  self.assertEqual(self.api('review_status'),before);self.assertEqual(self.fixture.trace,trace)
  print('PASS actual unauthorized POST headers rejected 403 before body read',flush=True)
  # Also keep the original full body unauthorized operation. Windows may
  # abort the connection before exposing a status when the server closes
  # with unread request bytes (record the abort, never label it a 403).
  try:
   self.assertEqual(self.api('review_enable',confirmation=True,auth_token='wrong',expected=403),{'error':'Brak dostępu.'})
   print('PASS full unauthorized POST returned HTTP 403',flush=True)
  except ConnectionAbortedError as err:
   if sys.platform!='win32' or getattr(err,'winerror',None)!=10053:raise
   print('FULL_UNAUTHORIZED_POST_TRANSPORT_ABORT WinError 10053; no HTTP status observed; verify state unchanged',flush=True)
  self.assertEqual(self.api('review_status'),before);self.assertEqual(self.fixture.trace,trace)
  self.assertTrue(self.api('review_enable',confirmation=True)['enabled']);self.assertEqual(self.fixture.trace,[])
  self.api('open',address=A,network_ceiling071='local_only',expected=400);self.assertEqual(self.fixture.trace,[]);a=self.open(A);p=self.pin(a);self.assertEqual(len(p['pins']),1)
  offer=self.api('review_links',id=a['id'],root=ROOT);self.assertEqual([(x['url'],x['fragment']) for x in offer['links']],[(A,'DrawBand'),(B,'LayerDock')]);self.assertEqual(len(self.fixture.trace),1)
  l=self.api('review_follow_prepare',offer_token=offer['offer_token'],index=0,symbol='DrawBand',phrase='local contour');self.assertFalse(l['network_required']);self.assertEqual(len(self.fixture.trace),1)
  x=self.api('review_follow_run',token=l['token'],plan_sha=l['plan_sha'],confirmation=True,network_ceiling071='local_only')['result'];self.assertFalse(x['network_attempted']);self.assertEqual([c['state'] for c in x['criteria']],['observed_context_only','observed_context_only']);self.assertEqual(len(self.fixture.trace),1)
  self.api('review_follow_run',token=l['token'],plan_sha=l['plan_sha'],confirmation=True,expected=400)
  offer=self.api('review_links',id=a['id'],root=ROOT);l=self.api('review_follow_prepare',offer_token=offer['offer_token'],index=1,symbol='LayerDock',phrase='Never observed.');self.assertTrue(l['network_required']);self.assertEqual(len(self.fixture.trace),1)
  self.api('review_follow_run',token=l['token'],plan_sha=l['plan_sha'],confirmation=False,expected=400);self.api('review_follow_run',token=l['token'],plan_sha=l['plan_sha'],confirmation=True,network_ceiling071='local_only',expected=400);self.assertEqual(len(self.fixture.trace),1)
  x=self.api('review_follow_run',token=l['token'],plan_sha=l['plan_sha'],confirmation=True)['result'];self.assertTrue(x['network_attempted']);self.assertFalse(x['truth_verified']);self.assertEqual([c['state'] for c in x['criteria']],['observed_context_only','unknown']);self.assertEqual(self.fixture.trace,[('docs.example.org','/manual/guide.html'),('docs.example.org','/manual/reference.html')]);self.assertNotIn('Never observed.',str(x['source_receipt']))
  c=self.open(C);pins=self.pin(c)['pins'];self.fixture.pages=pages(12,13)
  plan=self.api('review_compare',ids=[p['receipt_id'] for p in pins],question='Porównaj masę Noro.',phrase='Nieodczytane wymaganie',before='Masa Noro wynosi',unit='kg',after='w obudowie.');self.assertEqual(len(self.fixture.trace),3)
  x=self.api('review_compare_run',token=plan['token'],plan_sha=plan['plan_sha'],confirmation=True,network_ceiling071='local_only')['result'];self.assertEqual([z['state'] for z in x['criteria']],['unknown','conflicting_declarations']);self.assertEqual([z['context'] for z in x['criteria'][1]['evidence']],[KEYWORDS+'5 kg w obudowie.',KEYWORDS+'7 kg w obudowie.']);self.assertFalse(x['truth_verified']);self.assertFalse(x['network_attempted']);self.assertEqual(len(self.fixture.trace),3)
  self.api('review_disable',confirmation=True);self.assertFalse(self.api('review_status')['enabled']);self.assertEqual(self.api('view')['entry']['address'],C);self.assertEqual(len(self.fixture.trace),3)
 def test_stale_review_and_legacy_preserved(self):
  a=self.open(A);self.api('review_enable',confirmation=True);self.api('review_pin',id=a['id'],expected=400);a=self.open(A);p=self.api('review_pin',id=a['id']);c=self.open(C);self.api('review_pin_approve',token=p['token'],display_sha=p['display_sha'],confirmation=True,expected=400);self.assertEqual(len(self.fixture.trace),3)
  old=self.api('review_pin',id=c['id']);self.post('chat_send',{'text':'co potrafisz?'});self.api('review_pin_approve',token=old['token'],display_sha=old['display_sha'],confirmation=True,expected=400);self.assertFalse(self.api('review_status')['enabled']);self.assertEqual(self.api('view')['entry']['address'],C);self.assertEqual(len(self.fixture.trace),3)
  prior=self.session;self.api('review_enable',confirmation=True);self.api('review_disable',confirmation=True,session=prior,expected=400);self.assertTrue(self.api('review_status')['enabled'])
if __name__=='__main__':unittest.main(verbosity=2)
