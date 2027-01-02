"""Actual authenticated local Chromium and exact selected synthetic project files."""
import hashlib,json,os,pathlib,queue,shutil,subprocess,sys,tempfile,threading,urllib.request,urllib.error
here=pathlib.Path(__file__).resolve().parent
product=here.parent.parent/'bob-python'
assert os.name=='nt' or sys.argv[1:]==['--linux-preflight']
assert hashlib.sha256((product/'python_signature_graph073.py').read_bytes()).hexdigest()=='a4869fdf2e4cc2cf0a246f715bd21ed018c517aab63dd00db3fa21fac1367295'
locked=(here/'locked.json').read_bytes();assert hashlib.sha256(locked).hexdigest()=='2579388a380519af2601da0bfb164ba2a65912aa45a7330a921d06eb1ef06591'
cases={x['id']:x for x in json.loads(locked)['cases']}
def hashes(root):
 return {p.relative_to(root).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
script=r"""
import sys
def audit(event,args):
 if event=='socket.connect' and args[1][0]!='127.0.0.1':raise RuntimeError('external network denied')
 if event in ('socket.gethostbyname','socket.gethostbyaddr','socket.getaddrinfo') and args[0] not in ('127.0.0.1','localhost'):raise RuntimeError('host lookup denied')
sys.addaudithook(audit)
import gui
from agent import Workspace,Memory
class NoModel(gui.PhotoOnlyModel):
 def complete(self,*a,**k):raise AssertionError('no model inference')
gui.serve(gui.State(Workspace(sys.argv[1]),Memory(sys.argv[2]),NoModel()),True)
"""
def http_preflight():
 with tempfile.TemporaryDirectory() as td:
  home=pathlib.Path(td).resolve(strict=True);root=home/'project';root.mkdir();appdata=home/'appdata';appdata.mkdir()
  for rel,body in cases['C02']['files'].items():p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body.encode())
  before=hashes(root);env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(appdata),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
  proc=subprocess.Popen([sys.executable,'-c',script,str(root),str(home/'history.sqlite')],cwd=product,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8')
  try:
   q=queue.Queue();threading.Thread(target=lambda:q.put(proc.stdout.readline()),daemon=True).start()
   line=q.get(timeout=30).strip();assert line.startswith('Otwórz ten prywatny lokalny adres: http://127.0.0.1:')
   url=line.split('adres: ',1)[1];origin,token=url.split('/#',1);body=json.dumps({'text':'Zdiagnozuj cały projekt','network_ceiling071':'local_only'}).encode()
   def send(path,body,auth=True):
    headers={'Content-Type':'application/json','Origin':origin}
    if auth:headers['X-Agent-Token']=token
    return urllib.request.urlopen(urllib.request.Request(origin+'/api/'+path,data=body,headers=headers),timeout=30)
   try:send('chat_send',body,False);raise AssertionError('tokenless accepted')
   except urllib.error.HTTPError as ex:assert ex.code==403
   with send('chat_stream',body) as reply:
    frames=[json.loads(x) for x in reply.read().decode().splitlines()]
   final=[x['result'] for x in frames if 'result' in x];assert len(final)==1 and not any('error' in x for x in frames)
   answer=final[0]['answer'];assert all(x in answer for x in ('Znaleziska: 1,','view.py:2','panel.py:2 (Panel)','brakuje argumentu name'));assert hashes(root)==before
   with send('close',b'{}') as reply:reply.read()
   proc.wait(timeout=20);assert proc.returncode==0
  finally:
   if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
   proc.stdout.close()
 print('PASS actual authenticated HTTP streamed response, tokenless held and exact bytes unchanged')
http_preflight()
if sys.argv[1:]==['--linux-preflight']:sys.exit(0)
from playwright.sync_api import sync_playwright,expect
with sync_playwright() as pw:
 opts={'headless':True}
 if os.name!='nt':
  opts.update(executable_path=shutil.which('chromium'),args=['--no-sandbox'])
 browser=pw.chromium.launch(**opts)
 try:
  for cid,required in [('C02',['Znaleziska: 1,','view.py:2','panel.py:2 (Panel)','brakuje argumentu name']),('C04',['Znaleziska: 0,','sprawdzone 1','Nie znalazłem potwierdzonego problemu'])]:
   with tempfile.TemporaryDirectory() as td:
    home=pathlib.Path(td).resolve(strict=True);root=home/'project';root.mkdir();appdata=home/'appdata';appdata.mkdir()
    for rel,body in cases[cid]['files'].items():p=root/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body.encode())
    before=hashes(root);env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(appdata),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
    proc=subprocess.Popen([sys.executable,'-c',script,str(root),str(home/'history.sqlite')],cwd=product,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8')
    try:
     q=queue.Queue();threading.Thread(target=lambda:q.put(proc.stdout.readline()),daemon=True).start()
     line=q.get(timeout=30).strip();assert line.startswith('Otwórz ten prywatny lokalny adres: http://127.0.0.1:'),'real host start failed'
     url=line.split('adres: ',1)[1];origin=url.split('/#',1)[0];assert '#'+url.split('#',1)[1] in url
     try:urllib.request.urlopen(urllib.request.Request(origin+'/api/chat_send',data=b'{"text":"tokenless synthetic"}',headers={'Content-Type':'application/json'}),timeout=5);raise AssertionError('tokenless API unexpectedly allowed')
     except urllib.error.HTTPError as ex:assert ex.code in (401,403),ex.code
     page=browser.new_page(viewport={'width':1000,'height':900})
     try:
      page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') else route.abort())
      page.goto(url);expect.set_options(timeout=30000)
      field=page.locator('#chat-input');expect(field).to_be_visible();field.fill('Zdiagnozuj cały projekt')
      page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last
      for token in required:expect(last).to_contain_text(token)
      expect(page.locator('#chat-send')).to_be_enabled();assert hashes(root)==before
      # Real authenticated response remains visible; no hidden API or injected state.
      print(json.dumps({'id':cid,'required_visible':required,'unchanged_bytes':True,'tokenless_held':True},ensure_ascii=False,sort_keys=True))
      page.on('dialog',lambda dialog:dialog.accept());page.locator('#tools-toggle').click();page.locator('#close').click()
      expect(page.locator('body')).to_contain_text('Agent zakończony')
     finally:page.close()
     proc.wait(timeout=20);assert proc.returncode==0
    finally:
     if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
     proc.stdout.close()
 finally:browser.close()
print('PASS actual authenticated Chromium selected-project positive/clean visible response, exact source unchanged; platform='+os.name)
