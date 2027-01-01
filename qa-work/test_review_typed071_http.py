"""Authenticated actual State/Handler typed research in same browser owner; synthetic localhost only."""
import os,sys,queue,threading,json,urllib.request,urllib.error,unittest,http.client
from pathlib import Path
from http.server import HTTPServer
import gui
from agent import Workspace,Memory
import test_typed_research071 as benchmark
import typed_research071 as typed
class NoModel:
 def complete(self,*arg):raise AssertionError('no model')
class Integration(unittest.TestCase):
 def setUp(self):
  self.fixture=benchmark.Test();self.fixture.setUp();self.q=queue.Queue()
  def serve():
   mem=Memory(':memory:');s=gui.State(Workspace(Path(os.environ['BOB071_TEST_ROOT'])),mem,NoModel());server=HTTPServer(('127.0.0.1',0),gui.Handler);server.state=s;self.q.put((server,s.token));server.serve_forever();server.server_close();mem.db.close()
  self.host=threading.Thread(target=serve,daemon=True);self.host.start();self.server,self.token=self.q.get(timeout=5);self.url=f'http://127.0.0.1:{self.server.server_port}';self.session=None
 def tearDown(self):
  self.server.shutdown();self.host.join();self.fixture.tearDown()
 def api(self,op,expected=200,auth_token=None,**data):
  if op.startswith('review_') and op not in ('review_enable','review_status'):data.setdefault('session',self.session)
  r=self.post('browser066',dict(op=op,**data),expected,auth_token)
  if 'enabled' in r:self.session=r.get('session')
  return r
 def post(self,path,data,expected=200,auth_token=None):
  req=urllib.request.Request(self.url+'/api/'+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':self.token if auth_token is None else auth_token,'Origin':self.url})
  try:
   with urllib.request.urlopen(req,timeout=20) as r:self.assertEqual(r.status,expected);return json.loads(r.read())
  except urllib.error.HTTPError as e:self.assertEqual(e.code,expected);return json.loads(e.read())
 def case(self,c):
  g,_=self.fixture.use(c);return {'question':c.question,'fields':[{'label':x.prefix[:-2],'unit':x.unit} for x in c.criteria]}
 def test_all_eight_through_authenticated_state(self):
  self.api('review_enable',confirmation=True);owner=self.session
  self.case(benchmark.CASES[0]);entry=self.api('open',address='https://r01-4.example.org/docs')['entry'];offer=self.api('review_pin',id=entry['id']);pins=self.api('review_pin_approve',token=offer['token'],display_sha=offer['display_sha'],confirmation=True)['pins'];self.assertEqual(len(pins),1)
  for c in benchmark.CASES:
   d=self.case(c);p=self.api('review_typed_prepare',**d);self.assertEqual(self.fixture.server.trace,[]);self.assertEqual(p['plan']['scope'],owner)
   # Auth is intentionally checked before reading the POST body. Require
   # an exact 403 from real headers without racing unread body transport.
   denied_body=json.dumps({'op':'review_typed_run','session':owner,'token':p['token'],'plan_sha':p['plan_sha'],'confirmation':True}).encode()
   before=self.api('review_status');trace=list(self.fixture.server.trace)
   conn=http.client.HTTPConnection('127.0.0.1',self.server.server_port,timeout=20)
   try:
    conn.request('POST','/api/browser066',headers={'Content-Type':'application/json','Content-Length':str(len(denied_body)),'X-Agent-Token':'wrong','Origin':self.url})
    response=conn.getresponse();self.assertEqual(response.status,403);self.assertEqual(json.loads(response.read()),{'error':'Brak dostępu.'})
   finally:conn.close()
   self.assertEqual(self.api('review_status'),before);self.assertEqual(self.fixture.server.trace,trace)
   print('PASS actual unauthorized typed POST headers rejected 403 before body read',flush=True)
   # Keep original full-body wrong-token attempt. If Windows aborts before
   # a response is observable, record the transport result accurately.
   try:
    self.assertEqual(self.api('review_typed_run',expected=403,auth_token='wrong',token=p['token'],plan_sha=p['plan_sha'],confirmation=True),{'error':'Brak dostępu.'})
    print('PASS full unauthorized typed POST returned HTTP 403',flush=True)
   except ConnectionAbortedError as err:
    if sys.platform!='win32' or getattr(err,'winerror',None)!=10053:raise
    print('FULL_UNAUTHORIZED_TYPED_POST_TRANSPORT_ABORT WinError 10053; no HTTP status observed; verify state unchanged',flush=True)
   self.assertEqual(self.api('review_status'),before);self.assertEqual(self.fixture.server.trace,trace);self.assertEqual(self.fixture.server.trace,[])
   # All original positive requests below use the SAME token/plan_sha:
   # a consumed/replaced plan would fail explicit execution.
   self.api('review_typed_run',expected=400,token=p['token'],plan_sha=p['plan_sha'],confirmation=False);self.assertEqual(self.fixture.server.trace,[])
   self.api('review_typed_run',expected=400,token=p['token'],plan_sha=p['plan_sha'],confirmation=True,network_ceiling071='local_only');self.assertEqual(self.fixture.server.trace,[])
   r=self.api('review_typed_run',token=p['token'],plan_sha=p['plan_sha'],confirmation=True,network_ceiling071='legacy');b=r['result'];self.assertEqual(r['session'],owner);self.assertEqual(r['pins'],pins);self.assertFalse(b['truth_verified']);self.assertFalse(b['current_verified']);self.assertEqual([(x['state'],tuple(v['value'] for v in x['evidence'])) for x in b['criteria']],list(c.expected));self.assertEqual(len(self.fixture.server.trace),1+len(c.pages));self.assertEqual(self.api('review_status',network_ceiling071='local_only')['result'],b)
   self.api('review_typed_run',expected=400,token=p['token'],plan_sha=p['plan_sha'],confirmation=True);self.assertEqual(len(self.fixture.server.trace),1+len(c.pages))
  self.api('review_disable',confirmation=True,network_ceiling071='local_only');self.assertFalse(self.api('review_status')['enabled'])
 def test_local_ceiling_and_shared_owner_stale(self):
  self.api('review_enable',confirmation=True);d=self.case(benchmark.CASES[0]);self.api('review_typed_prepare',expected=400,network_ceiling071='local_only',**d);self.assertEqual(self.fixture.server.trace,[])
  old=self.api('review_typed_prepare',**d);new=self.api('review_typed_prepare',**d);self.api('review_typed_run',expected=400,token=old['token'],plan_sha=old['plan_sha'],confirmation=True);self.assertEqual(self.fixture.server.trace,[])
  self.post('chat_send',{'text':'co potrafisz?','network_ceiling071':'local_only'});self.api('review_typed_run',expected=400,token=new['token'],plan_sha=new['plan_sha'],confirmation=True);self.assertFalse(self.api('review_status')['enabled']);self.assertEqual(self.fixture.server.trace,[])
if __name__=='__main__':unittest.main(verbosity=2)
