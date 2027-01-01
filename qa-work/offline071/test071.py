"""Actual State and provider transport test. Synthetic DNS/connection only; localhost real."""
import tempfile,pathlib,socket,unittest,json,threading,urllib.request
from unittest.mock import patch
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import gui,agent,turn_ceiling071 as cap,public_web,web_search,github_control,workshop
from fixtures070 import files
from test_conversation_failure070 import LocalServer
class Gate(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();p=pathlib.Path(self.tmp.name);self.root=p/'project';self.root.mkdir();self.original=files()
  for k,v in self.original.items():(self.root/k).write_bytes(v)
  self.state=gui.State(agent.Workspace(self.root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=False)
  self.dns=[];self.conn=[]
  old_dns=socket.getaddrinfo;old_conn=socket.create_connection
  def dns(host,*a,**k):
   if host=='127.0.0.1':return old_dns(host,*a,**k)
   self.dns.append(host)
   return [(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))]
  def conn(address,*a,**k):
   if address[0]=='127.0.0.1':return old_conn(address,*a,**k)
   self.conn.append(address);raise OSError('synthetic public transport cut before network')
  self.p1=patch.object(socket,'getaddrinfo',dns);self.p2=patch.object(socket,'create_connection',conn)
  self.p1.start();self.p2.start()
 def tearDown(self):
  self.p2.stop();self.p1.stop();self.state.m.db.close()
  self.assertEqual(self.original,{p.name:p.read_bytes() for p in self.root.iterdir()});self.tmp.cleanup()
 def send(self,t,mode='local_only'):
  return self.state.action('chat_send',{'text':t,'network_ceiling071':mode})
 def clean(self):self.assertEqual((self.dns,self.conn),([],[]))
 def test_actual_local_tool_and_public_scopes(self):
  r=self.send('Sprawdź strukturę CSV w pliku Tabela.csv');self.assertIn('CSV:',r['answer']);self.clean()
  for text in ('Przeszukaj internet o publicznej definicji kompresji.','Otwórz https://www.iana.org/about','Wyszukaj w Wikipedii kompresja','Wyszukaj w internecie kompresja','Co to jest rekurencja?'):
   r=self.send(text);self.assertTrue(r['answer']);self.clean()
  # Later user explicitly chooses online for this new turn. Tests actual DNS
  # and connect path, but no external packets exist.
  self.send('Wyszukaj w Wikipedii kompresja','legacy')
  self.assertTrue(self.dns);self.assertTrue(self.conn)
 def test_typed_input_invalid_no_history(self):
  before=self.state.chat.history()
  for bad in (False,None,1,{},[], 'public_read','LOCAL_ONLY','legacy\n'):
   with self.assertRaises(ValueError):self.send('Otwórz https://www.iana.org/about',bad)
  self.assertEqual(before,self.state.chat.history());self.clean()
 def test_all_direct_public_effect_entries_block_before_io(self):
  with cap.scope(cap.Mode.LOCAL_ONLY):
   for action in (lambda:public_web.pinned_ip('www.iana.org'),lambda:public_web.PinnedHTTPS('www.iana.org','93.184.216.34',2).connect(),lambda:public_web.read_url('https://www.iana.org/about'),lambda:web_search.search('optyka'),lambda:web_search.general_html('optyka'),lambda:web_search.specialized('wiki','optyka'),lambda:agent._request_json('https://api.github.com/repos/a/b'),lambda:workshop.public_status()):
    with self.assertRaises(cap.Blocked):action()
   # Nested legacy cannot widen restriction.
   with cap.scope(cap.Mode.LEGACY):
    with self.assertRaises(cap.Blocked):public_web.pinned_ip('www.iana.org')
   self.clean()
  self.assertTrue(cap.permits(cap.Effect.PUBLIC_READ))
 def test_existing_transport_request_and_remote_artifact_block(self):
  import http.client
  # Synthetic credential-shaped value is never sent; constructor only.
  transport=github_control.Transport('github_pat_SYNTHETIC_OFFLINE_TEST')
  conn=public_web.PinnedHTTPS('www.iana.org','93.184.216.34',2)
  with patch.object(http.client.HTTPSConnection,'request',side_effect=AssertionError('unexpected send')) as send,patch.object(transport.opener,'open',side_effect=AssertionError('unexpected remote')) as remote:
   with cap.scope(cap.Mode.LOCAL_ONLY):
    with self.assertRaises(cap.Blocked):conn.request('GET','/about')
    with self.assertRaises(cap.Blocked):transport.request('GET','/repos/synthetic/project')
    with self.assertRaises(cap.Blocked):transport.artifact_zip('/repos/synthetic/project/actions/artifacts/123/zip')
   self.assertEqual(send.call_count,0);self.assertEqual(remote.call_count,0)
  self.clean()
 def test_local_inference_actual_http_and_host_boundary(self):
  server=LocalServer(200,json.dumps({'choices':[{'message':{'content':json.dumps({'name':'final','arguments':{'text':'Syntetyczna odpowiedź modelu lokalnego.'}})},'finish_reason':'stop'}]}).encode())
  try:
   self.state.agent.model=server.model
   r=self.send('Czym jest kompresja?')
   self.assertEqual(r['answer'],'Syntetyczna odpowiedź modelu lokalnego.')
   self.assertEqual(len(server.calls),1);self.clean()
   for bad in ('http://localhost:1234/v1/chat/completions','http://127.0.0.1:1234/x','http://127.0.0.1:1234@evil.example/v1/chat/completions','http://127.0.0.1:1234/v1/chat/completions?x=3','https://127.0.0.1:1234/v1/chat/completions'):
    self.assertFalse(cap.local_inference_url(bad))
  finally:server.close()
 def test_local_model_redirect_never_outbound(self):
  class Redirect(BaseHTTPRequestHandler):
   def do_POST(self):self.send_response(307);self.send_header('Location','https://example.org/collect');self.end_headers()
   def log_message(self,*_):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),Redirect);t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
  try:
   req=urllib.request.Request('http://127.0.0.1:'+str(server.server_port)+'/v1/chat/completions',data=b'{}')
   with cap.scope(cap.Mode.LOCAL_ONLY):
    with self.assertRaises(cap.Blocked):cap.open_json(req,2)
    with cap.model_endpoint(req.full_url):
     wrong_port=server.server_port+1 if server.server_port<65535 else server.server_port-1
     wrong=urllib.request.Request('http://127.0.0.1:'+str(wrong_port)+'/v1/chat/completions',data=b'{}')
     with self.assertRaises(cap.Blocked):cap.open_json(wrong,2)
     with self.assertRaises(cap.Blocked):cap.open_json(req,2)
   self.clean()
  finally:server.shutdown();server.server_close();t.join()
 def test_ceiling_cleared_on_exception(self):
  with self.assertRaises(RuntimeError):
   with cap.scope(cap.Mode.LOCAL_ONLY):
    raise RuntimeError('test')
  self.assertTrue(cap.permits(cap.Effect.PUBLIC_READ))
if __name__=='__main__':unittest.main(verbosity=2)
