"""Actual State and exact locked loopback, candidate or released baseline."""
import sys,os,ipaddress,http.client,http.server,tempfile,threading,json
from pathlib import Path
from unittest.mock import patch
import fixture077 as F
def audit(event,args):
 if event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyname'):
  a=args[1] if event in ('socket.connect','socket.bind') else args[0]
  if isinstance(a,tuple):a=a[0]
  assert a in ('127.0.0.1','localhost','::1'),'nonloopback blocked'
sys.addaudithook(audit)
import gui,web_search,public_web
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a,**k):raise AssertionError('no inference')
class Pinned(http.client.HTTPConnection):
 def __init__(self,host,ip,timeout):super().__init__('127.0.0.1',sv.server_port,timeout=timeout);self.public=host
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):
  assert m=='GET' and body is None and not encode_chunked
  super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
C=F.C
with tempfile.TemporaryDirectory() as td:
 home=Path(td)/'home';home.mkdir();project=Path(td)/'project';project.mkdir()
 os.environ.update(HOME=str(home),USERPROFILE=str(home),APPDATA=str(home),LOCALAPPDATA=str(home))
 sv=http.server.HTTPServer(('127.0.0.1',0),F.Handler);sv.trace=Path(td)/'trace';sv.trace.write_text('')
 t=threading.Thread(target=sv.serve_forever,daemon=True);t.start();mem=Memory(':memory:')
 try:
  with patch.object(public_web,'PinnedHTTPS',Pinned),patch.object(web_search,'PinnedHTTPS',Pinned),patch.object(public_web,'pinned_ip',lambda h:'93.184.216.34'),patch.object(web_search,'pinned_ip',lambda h:'93.184.216.34'),patch.object(gui,'public_status',lambda:True):
   st=gui.State(Workspace(project),mem,NoModel())
   def send(q,m='legacy'):
    r=st.action('chat_send',{'text':q,'network_ceiling071':m});a=st.chat.last_anchor() or {};print(json.dumps({'q':q,'answer':r['answer'],'sources':a.get('sources',[])},ensure_ascii=False));return r['answer'],a
   def seen(n):assert [json.loads(x) for x in sv.trace.read_text().splitlines()]==F.EXPECTED[:n]
   def no_old(x):return not any(q in x for q in C['prior']['body'])
   r,a=send(C['prior']['question']);seen(3);assert a['sources']==C['prior']['urls'] and all(x in r for x in C['prior']['body'])
   r,b=send(C['refresh']);seen(4);assert a==b and 'Zachowuję poprzednie fragmenty' in r
   r,b=send(C['follow2'],'local_only');seen(4);assert a==b and C['prior']['body'][1] in r
   r,b=send(C['failed']['question']);seen(8);assert 'Porównanie niepełne' in r
   old=bool(b.get('sources'));r,b=send(C['follow'],'local_only');seen(8);stale=not no_old(r)
   assert old==stale
   r,b=send(C['history'],'local_only');seen(8);assert all(x in r for x in C['prior']['body'])
   r,b=send(C['fresh']['question']);seen(12);assert b['sources']==C['fresh']['urls'] and all(x in r for x in C['fresh']['body'])
   r,b=send(C['follow'],'local_only');seen(12);assert C['fresh']['body'][0] in r and no_old(r)
   st.action('chat_clear',{});r,b=send(C['history'],'local_only');seen(12);assert not b.get('sources') and no_old(r)
   assert old==('baseline' in sys.argv)
   print('PASS locked sequence 12 exact GET local0 stale='+str(stale))
 finally:mem.db.close();sv.shutdown();t.join();sv.server_close()
