"""QA-owned native State child. No model inference, public sockets or subprocess."""
import sys,os,subprocess,threading,queue,http.client,urllib.parse,json
from pathlib import Path
H=Path(__file__).resolve().parent;base=H.parents[1]
cases=json.loads((H/'cases.json').read_bytes())
CHILD=r'''
import sys,os,socket
from pathlib import Path
from agent import Workspace,Memory
from gui import State,serve,PhotoOnlyModel
_fqdn=socket.getfqdn
socket.getfqdn=lambda name='': '127.0.0.1' if name=='127.0.0.1' else _fqdn(name)
class NoModel(PhotoOnlyModel):
 def __init__(self):self.calls=0
 def complete(self,*a,**k):
  self.calls+=1
  raise AssertionError('Unexpected model invocation')
def audit(event,args):
 if event=='socket.bind':assert args[1][0]=='127.0.0.1','unexpected listening endpoint'
 if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):
  raise AssertionError('No outbound network or process')
sys.addaudithook(audit)
m=NoModel();s=State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),m,False)
def deny(*a,**k):raise AssertionError('No generic project read or directory sweep')
s.w.read=deny;s.w.list_files=deny
serve(s,no_browser=True)
print('QA_MODEL_CALLS='+str(m.calls),flush=True)
'''
def api(url,route,data,authorized=True):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  h={'Content-Type':'application/json'}
  if authorized:h['X-Agent-Token']=u.fragment
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),h);r=c.getresponse();return r.status,r.read()
 finally:c.close()
def server(root,db):
 env=dict(os.environ);private=db.parent.resolve(strict=True)/'private-localappdata';private.mkdir(exist_ok=True)
 env.update({'LOCALAPPDATA':str(private.resolve(strict=True)),'HOME':str(private),'USERPROFILE':str(private),'APPDATA':str(private),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','ANDROID_HOME':'','ANDROID_SDK_ROOT':'','PYTHONPATH':os.pathsep.join(map(str,(base/'bob-python',base/'qa-work',H)))})
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],cwd=str(db.parent),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 p.qa_url=None
 try:
  q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
  line=q.get(timeout=30).decode('utf-8','strict').strip();prefix='Otwórz ten prywatny lokalny adres: '
  if not line.startswith(prefix):raise RuntimeError('QA_CHILD_STARTUP_NO_ENDPOINT')
  url=line[len(prefix):];u=urllib.parse.urlsplit(url)
  if u.scheme!='http' or u.hostname!='127.0.0.1' or not u.port or not u.fragment:raise RuntimeError('QA_CHILD_STARTUP_INVALID_ENDPOINT')
  p.qa_url=url;return p,url
 except BaseException:
  stop(p,expected=None);raise
def stop(p,expected=0):
 if p is None:return
 try:
  if p.poll() is None and p.qa_url:
   status,_=api(p.qa_url,'close',{});assert status==200;p.wait(timeout=20);assert p.returncode==0
  elif p.poll() is None:p.terminate();p.wait(timeout=20)
  if expected is not None:
   out=p.stdout.read().decode('utf-8','strict').splitlines();err=p.stderr.read()
   assert out==['QA_MODEL_CALLS='+str(expected)] and err==b'',('unexpected child terminal metadata',len(out),len(err))
 finally:
  if p.poll() is None:p.kill();p.wait(timeout=20)
  p.stdout.close();p.stderr.close()
def intercept_local(page,url,external):
 port=urllib.parse.urlsplit(url).port
 def intercept(route):
  u=urllib.parse.urlsplit(route.request.url)
  if u.scheme in ('http','https') and (u.hostname!='127.0.0.1' or u.port!=port):external.append('blocked external request');route.abort();return
  route.continue_()
 page.route('**/*',intercept)
