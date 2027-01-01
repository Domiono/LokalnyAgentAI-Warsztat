"""Actual HTTP/Node boot trace with synthetic network cut; old reproduction or fixed proof."""
import tempfile,pathlib,threading,queue,json,socket,os,subprocess,traceback,sys
from http.server import HTTPServer
from unittest.mock import patch
import gui,agent
from fixtures070 import files
D=pathlib.Path(__file__).parent;mode=sys.argv[1]
with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{'LOCALAPPDATA':td,'NO_PROXY':'*','no_proxy':'*'}):
 p=pathlib.Path(td);root=p/'project';root.mkdir();original=files()
 for n,b in original.items():(root/n).write_bytes(b)
 ready=queue.Queue();out=[];dns=[];old=socket.create_connection;old_dns=socket.getaddrinfo
 def connect(addr,*a,**k):
  if addr[0]=='127.0.0.1':return old(addr,*a,**k)
  out.append((addr,[f.name for f in traceback.extract_stack() if f.name in ('do_POST','action','public_status','load','info','connect')]))
  raise OSError('synthetic outbound cut')
 def resolve(host,*a,**k):
  if host=='127.0.0.1':return old_dns(host,*a,**k)
  dns.append(host);raise AssertionError('unexpected DNS outside localhost')
 def worker():
  state=gui.State(agent.Workspace(root),agent.Memory(p/'h.sqlite'),gui.PhotoOnlyModel(),network=False)
  with HTTPServer(('127.0.0.1',0),gui.Handler) as s:
   s.state=state;ready.put((s,s.server_port,state.token))
   try:s.serve_forever()
   finally:state.m.db.close()
 t=threading.Thread(target=worker);t.start();server,port,token=ready.get(timeout=5)
 try:
  with patch.object(socket,'create_connection',connect),patch.object(socket,'getaddrinfo',resolve):
   command=['node',str(D/'startup-node071.js'),str(pathlib.Path(gui.__file__)),f'http://127.0.0.1:{port}',token,mode]
   r=subprocess.run(command,capture_output=True,text=True,timeout=30);assert r.returncode==0,r.stderr;print(r.stdout.strip())
  if mode=='old' or mode=='explicit':
   assert len(out)==1 and out[0][0]==('api.github.com',443) and 'public_status'in out[0][1] and 'action'in out[0][1],out
  else:assert out==[] and dns==[],(out,dns)
  print('actual trace:',out,'DNS:',dns,'mode:',mode)
  assert original=={f.name:f.read_bytes() for f in root.iterdir()}
 finally:server.shutdown();t.join(5);assert not t.is_alive()
