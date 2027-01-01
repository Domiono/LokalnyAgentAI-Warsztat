"""Actual authenticated HTTP/NDJSON ingress and scope isolation; no public traffic."""
import pathlib,tempfile,threading,queue,json,socket,http.client,unittest
from http.server import HTTPServer
from unittest.mock import patch
import gui,agent
from fixtures070 import files
class HTTP(unittest.TestCase):
 def test_stream_and_nonstream_same_ceiling(self):
  with tempfile.TemporaryDirectory() as td:
   p=pathlib.Path(td);root=p/'project';root.mkdir();original=files()
   for k,v in original.items():(root/k).write_bytes(v)
   ready=queue.Queue();dns_calls=[];outbound=[]
   orig_dns=socket.getaddrinfo;orig_conn=socket.create_connection
   def dns(host,*a,**k):
    if host=='127.0.0.1':return orig_dns(host,*a,**k)
    dns_calls.append(host);return [(socket.AF_INET,socket.SOCK_STREAM,6,'',('93.184.216.34',443))]
   def connect(address,*a,**k):
    if address[0]=='127.0.0.1':return orig_conn(address,*a,**k)
    outbound.append(address);raise OSError('synthetic outbound cut')
   def worker():
    state=gui.State(agent.Workspace(root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=False)
    with HTTPServer(('127.0.0.1',0),gui.Handler) as s:
     s.state=state;ready.put((s,s.server_port,state.token))
     try:s.serve_forever()
     finally:state.m.db.close()
   t=threading.Thread(target=worker,daemon=True);t.start();server,port,token=ready.get(timeout=5)
   def post(name,data,auth=True):
    c=http.client.HTTPConnection('127.0.0.1',port,timeout=10)
    try:
     c.request('POST','/api/'+name,json.dumps(data).encode(),{'Content-Type':'application/json','X-Agent-Token':token if auth else ''})
     r=c.getresponse();raw=r.read()
     if name=='chat_stream' and r.status==200:return r.status,[json.loads(l) for l in raw.splitlines()]
     return r.status,json.loads(raw)
    finally:c.close()
   try:
    with patch.object(socket,'getaddrinfo',dns),patch.object(socket,'create_connection',connect):
     self.assertEqual(post('chat_send',{'text':'Wyszukaj w Wikipedii kompresja','network_ceiling071':'local_only'},False)[0],403)
     code,r=post('chat_send',{'text':'Wyszukaj w Wikipedii kompresja','network_ceiling071':'local_only'})
     self.assertEqual(code,200);self.assertEqual((dns_calls,outbound),([],[]))
     code,r=post('chat_stream',{'text':'Sprawdź strukturę CSV w pliku Tabela.csv','network_ceiling071':'local_only'})
     self.assertEqual(code,200);self.assertIn('CSV:',r[-1]['result']['answer'])
     code,r=post('chat_stream',{'text':'Otwórz https://www.iana.org/about','network_ceiling071':'local_only'})
     self.assertEqual(code,200);self.assertIn('result',r[-1]);self.assertEqual((dns_calls,outbound),([],[]))
     code,r=post('chat_stream',{'text':'Wyszukaj w Wikipedii kompresja','network_ceiling071':False})
     self.assertEqual(code,200);self.assertIn('error',r[-1]);self.assertEqual((dns_calls,outbound),([],[]))
     code,r=post('chat_stream',{'text':'Wyszukaj w Wikipedii kompresja','network_ceiling071':'legacy'})
     self.assertEqual(code,200);self.assertIn('result',r[-1]);self.assertTrue(dns_calls and outbound)
   finally:server.shutdown();t.join(timeout=5)
   self.assertFalse(t.is_alive());self.assertEqual(original,{f.name:f.read_bytes() for f in root.iterdir()})
if __name__=='__main__':unittest.main(verbosity=2)
