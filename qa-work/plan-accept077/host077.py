"""Actual localhost State child; synthetic project only, no outbound/model/build."""
import os,sys,subprocess,threading,queue,http.client,urllib.parse,json
from pathlib import Path
H=Path(__file__).resolve().parent
CHILD=r'''
import sys,os,socket
from pathlib import Path
from agent import Workspace,Memory
from gui import State,serve,PhotoOnlyModel
import docx_program069,native_calc069,native_form069,native_timer069,native_composed_form069
_fqdn=socket.getfqdn
socket.getfqdn=lambda name='': '127.0.0.1' if name=='127.0.0.1' else _fqdn(name)
class NoModel(PhotoOnlyModel):
 def __init__(self):self.calls=0
 def complete(self,*a,**k):self.calls+=1;raise AssertionError('unexpected inference')
model=NoModel();counts={'build':0,'external':0,'project_read':0}
def no_build(*a,**k):counts['build']+=1;raise AssertionError('no APK build')
for m in (docx_program069,native_calc069,native_form069,native_timer069,native_composed_form069):m.build_archive=no_build
def no_read(*a,**k):counts['project_read']+=1;raise AssertionError('no project read')
def audit(event,args):
 if event=='socket.bind':assert args[1][0]=='127.0.0.1'
 if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):
  counts['external']+=1;raise AssertionError('no external socket or process')
sys.addaudithook(audit)
s=State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),model,False);s.w.read=no_read;s.w.list_files=no_read
serve(s,no_browser=True)
assert counts=={'build':0,'external':0,'project_read':0} and model.calls==0
print('QA_COUNTS='+str(model.calls)+','+','.join(str(counts[k]) for k in ('build','external','project_read')),flush=True)
'''
def api(url,route,data,authorized=True,header_only=False):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  h={'Content-Type':'application/json','X-Agent-Token':u.fragment if authorized else 'invalid'}
  raw=b'' if header_only else json.dumps(data,ensure_ascii=False).encode()
  c.request('POST','/api/'+route,raw,h);r=c.getresponse();return r.status,r.read()
 finally:c.close()
def server(root,db):
 env=dict(os.environ);private=db.parent.resolve(strict=True)/'private-localappdata';private.mkdir(exist_ok=True)
 env.update({'LOCALAPPDATA':str(private),'HOME':str(private),'USERPROFILE':str(private),'APPDATA':str(private),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','ANDROID_HOME':'','ANDROID_SDK_ROOT':''})
 assert env.get('PYTHONPATH') # supplied exact product root by driver
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],cwd=str(db.parent),stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env);p.qa_url=None
 try:
  q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start();line=q.get(timeout=30).decode('utf-8','strict').strip();prefix='Otwórz ten prywatny lokalny adres: '
  if not line.startswith(prefix):raise RuntimeError('QA_CHILD_STARTUP_NO_ENDPOINT')
  url=line[len(prefix):];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment;p.qa_url=url;return p,url
 except BaseException:stop(p,expected=False);raise
def stop(p,expected=True):
 if p is None:return
 try:
  if p.poll() is None and p.qa_url:
   assert api(p.qa_url,'close',{})[0]==200;p.wait(timeout=20);assert p.returncode==0
  elif p.poll() is None:p.terminate();p.wait(timeout=20)
  if expected:
   out=p.stdout.read().decode('utf-8','strict').splitlines();err=p.stderr.read();assert out==['QA_COUNTS=0,0,0,0'] and err==b'',('unexpected child terminal metadata',len(out),len(err))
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
