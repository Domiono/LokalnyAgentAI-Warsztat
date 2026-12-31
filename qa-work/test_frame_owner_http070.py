"""Actual single-thread authenticated HTTP State and synthetic localhost public bodies."""
import os,pathlib,tempfile,threading,queue,json,urllib.request,urllib.error,unittest
from unittest.mock import patch
from http.server import HTTPServer,ThreadingHTTPServer
import gui,agent
from fixtures070 import setup,READ,CRIT
from test_program_pilot_ui070 import FORM,GOAL
from test_public070_http import Fixture,Transport
PUBLIC={'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira bez akumulatora','phrase':'Obudowa Lira jest aluminiowa.','measure_before':'Masa Lira bez akumulatora wynosi','measure_unit':'kg','measure_after':'w obudowie.'}
class T(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.temp.name)/'project';self.root.mkdir();self.original=setup(self.root);self.key=os.urandom(32)
  self.fixture=ThreadingHTTPServer(('127.0.0.1',0),Fixture);self.fixture.trace=[];self.results=[]
  self.ft=threading.Thread(target=self.fixture.serve_forever,daemon=True);self.ft.start()
  self.dns=patch('public_web.pinned_ip',side_effect=lambda h:'93.184.216.34');self.dns.start()
  self.transport=patch('public_web.PinnedHTTPS',side_effect=lambda h,ip,timeout:Transport(h,self.fixture.server_port,timeout,self.results));self.transport.start()
  self.q=queue.Queue()
  def host():
   mem=agent.Memory(':memory:');s=gui.State(agent.Workspace(self.root),mem,gui.PhotoOnlyModel(),network=False)
   s._pilot070_host_key_provider=s._program070_host_key_provider=s._public070_host_key_provider=lambda *x:self.key
   server=HTTPServer(('127.0.0.1',0),gui.Handler);server.state=s;self.q.put((server,s.token));server.serve_forever();server.server_close();mem.db.close()
  self.host=threading.Thread(target=host,daemon=True);self.host.start();self.server,self.token=self.q.get(timeout=10);self.url='http://127.0.0.1:'+str(self.server.server_port)
 def tearDown(self):
  self.server.shutdown();self.host.join();self.transport.stop();self.dns.stop();self.fixture.shutdown();self.fixture.server_close();self.ft.join()
  self.assertTrue(all(r.closed for r in self.results));self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},self.original);self.temp.cleanup()
 def api(self,name,data=None,expected=200):
  q=urllib.request.Request(self.url+'/api/'+name,json.dumps(data or {}).encode(),headers={'Content-Type':'application/json','X-Agent-Token':self.token,'Origin':self.url})
  try:
   with urllib.request.urlopen(q,timeout=20) as r:self.assertEqual(r.status,expected);raw=r.read()
  except urllib.error.HTTPError as e:self.assertEqual(e.code,expected);return json.loads(e.read())
  if name.endswith('_stream'):
   out=[json.loads(line) for line in raw.splitlines() if line];self.assertFalse(any('error' in x for x in out),out);return next(x['result'] for x in out if 'result' in x)
  return json.loads(raw)
 def enable(self):
  for k in ('pilot070_read_enable','turn070_enable','pilot070_public_enable','pilot070_program_enable'):self.api(k,{'confirmation':True})
 def test_actual_http_frame_question_keeps_current_program_token(self):
  self.enable();p=self.api('pilot070_program_manual',{'objective':GOAL,'form':FORM})
  before=self.api('chat_history')['history']
  out=self.api('chat_send',{'text':'Rozwiń to proszę.'})
  self.assertIn('frame_notice',out);self.assertEqual(self.api('chat_history')['history'],before)
  r=self.api('pilot070_program_select',{'token':p['token'],'graph_sha':p['graph_sha'],'confirmation':True})
  self.assertEqual(r['status'],'awaiting_approval');self.assertEqual(self.fixture.trace,[])
  self.api('pilot070_program_discard',{'token':r['token'],'confirmation':True})
  print('PASS actual HTTP transport epoch does not revoke exact program review on mere clarification',flush=True)
 def test_actual_http_public_review_survives_bound_read_frame(self):
  self.enable();p=self.api('pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})
  r=self.api('pilot070_read_stream',{'op':'select','token':p['token'],'confirmation':True});self.assertEqual(r['status'],'verified')
  review=self.api('pilot070_public_prepare',PUBLIC);before=self.api('chat_history')['history']
  draft='Co z tego wynika?'
  # Actual streaming route also advances transport epoch. Explicit prior
  # public review remains exact and no read occurred before separate action.
  f=self.api('chat_stream',{'text':draft});self.assertEqual(f['frame']['binding'],'signed_local_read')
  self.assertEqual(self.fixture.trace,[]);self.assertEqual(self.api('chat_history')['history'],before)
  v=self.api('turn070_choose',{'token':f['frame']['token'],'draft':draft,'choice':'cancel','confirmation':True})
  self.assertEqual(v['frame_choice']['status'],'cancelled');self.assertEqual(self.fixture.trace,[])
  # Actual previously reviewed public token accepted, exactly two synthetic
  # HTTP bodies fetched only after this explicit start.
  x=self.api('pilot070_public_stream',{'op':'start','token':review['token'],'confirmation':True})
  self.assertEqual(x['status'],'paused');self.assertEqual(self.fixture.trace,[('a.example.org','/doc'),('b.example.org','/doc')]);self.assertFalse(x['truth_verified'])
  print('PASS actual HTTP frame-only question and bound local cancel preserve exact unrelated public approval',flush=True)
if __name__=='__main__':unittest.main(verbosity=2)
