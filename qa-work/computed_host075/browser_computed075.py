import sys,os,tempfile,json,zipfile,io,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;base=H.parents[1];sys.path[:0]=[str(base/'qa-work'),str(base/'bob-python')];os.environ['PYTHONPATH']=os.pathsep.join(map(str,(base/'bob-python',base/'qa-work')));os.environ['ANDROID_HOME']='';os.environ['ANDROID_SDK_ROOT']=''
from playwright.sync_api import sync_playwright,expect

# QA-only exact loopback startup used by both paired fixtures; no child
# outbound DNS/connect/process, full native DPAPI when requested, no SDK.
import subprocess,threading,queue,http.client,urllib.parse,contextlib
CHILD=r'''
import sys,os,socket
from pathlib import Path
from agent import Workspace,Memory
_fqdn=socket.getfqdn
socket.getfqdn=lambda name='': '127.0.0.1' if name=='127.0.0.1' else _fqdn(name)
from gui import State,serve
class NoModel:
 def is_ready(self):return False
 def complete(self,*arg):raise AssertionError('No model')
def audit(event,args):
 if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):
  raise AssertionError('No outbound network, model or unrelated process')
sys.addaudithook(audit)
s=State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),NoModel(),False)
if sys.argv[3]=='synthetic':
 key=sys.stdin.buffer.read(32);assert len(key)==32
 s._program070_host_key_provider=lambda *x:key
serve(s,no_browser=True)
'''
def api(url,route,data,authorized=True):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=120)
 try:
  h={'Content-Type':'application/json'}
  if authorized:h['X-Agent-Token']=u.fragment
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),h);r=c.getresponse();return r.status,r.read()
 finally:c.close()
def server(root,db,key,native):
 env=dict(os.environ);private=db.parent.resolve(strict=True)/'private-localappdata';private.mkdir(exist_ok=True)
 env.update({'LOCALAPPDATA':str(private.resolve(strict=True)),'HOME':str(private),'USERPROFILE':str(private),'APPDATA':str(private),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1','ANDROID_HOME':'','ANDROID_SDK_ROOT':''})
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db),'native' if native else 'synthetic'],cwd=str(db.parent),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 p.qa_url=None
 try:
  if not native:p.stdin.write(key);p.stdin.flush()
  p.stdin.close();q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
  line=q.get(timeout=20).decode('utf-8','strict').strip();prefix='Otwórz ten prywatny lokalny adres: '
  if not line.startswith(prefix):raise RuntimeError('QA_CHILD_STARTUP_NO_ENDPOINT')
  url=line[len(prefix):];u=urllib.parse.urlsplit(url)
  if u.scheme!='http' or u.hostname!='127.0.0.1' or not u.port or not u.fragment:raise RuntimeError('QA_CHILD_STARTUP_INVALID_ENDPOINT')
  p.qa_url=url;return p,url
 except BaseException:
  stop(p);raise
def stop(p):
 if p is None:return
 try:
  if p.poll() is None and p.qa_url:
   status,_=api(p.qa_url,'close',{});assert status==200;p.wait(timeout=20);assert p.returncode==0
  elif p.poll() is None:p.terminate();p.wait(timeout=20)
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

import computed_record075 as computed,collection_form071 as form
fixture=json.loads((H/'manual_fixture.json').read_bytes());expected=form.manual(fixture)
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve(strict=True);project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched');db=w/'memory.db';key=os.urandom(32)
  options={'headless':True,'args':['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check']}
  if os.environ.get('BOB_PILOT070_CHROMIUM'):options['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**options);browser_version=browser.version;p,url=server(project,db,key,native)
  try:
   assert api(url,'pilot070_program_status',{},False)[0]==403
   page=browser.new_page(accept_downloads=True);errors=[];external=[];intercept_local(page,url,external);page.on('pageerror',lambda e:errors.append(str(e)));
   with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_history'),timeout=60000) as ready:page.goto(url,wait_until='domcontentloaded')
   assert ready.value.status==200
   def response(suffix):return lambda r:r.request.method=='POST' and r.url.endswith('/api/pilot070_program_'+suffix)
   with page.expect_response(response('status')) as rr:page.locator('#pg070 > summary').click()
   assert rr.value.json()=={'enabled':False,'saved':[]}
   with page.expect_response(response('enable')) as rr:page.locator('#pg-enable').click()
   assert rr.value.json()=={'enabled':True,'saved':[]};page.locator('#pg-goal').fill('Rejestr kosztów farby od powierzchni i stawki, z dodatkiem.');page.locator('#pg-collection-toggle').click()
   page.locator('#pg-collection-title').fill(fixture['title'])
   for i,f in enumerate(fixture['fields'],1):
    if i>1:page.locator('#pg-collection-add').click()
    page.get_by_label('Nazwa pola wpisu '+str(i),exact=True).fill(f['label']);page.get_by_label('Typ pola wpisu '+str(i),exact=True).select_option(f['type'])
   for i,c in enumerate(fixture['computed'],1):
    page.locator('#pg-collection-compute').click();page.get_by_label('Nazwa pola wyliczanego '+str(i),exact=True).fill(c['label']);sel=page.get_by_label('Element wzoru '+str(i),exact=True)
    # Display uses named human field labels, not f1/c1 technical IDs.
    opts=sel.locator('option').all_text_contents();assert 'Metry' in opts and 'Stawka' in opts and not any('f2'==x or 'c1'==x for x in opts)
    for t in c['tokens']:
     sel.select_option(t['kind']+':'+('' if t['kind']=='literal' else t['value']))
     if t['kind']=='literal':page.get_by_label('Liczba stała wzoru '+str(i),exact=True).fill(t['value'])
     page.get_by_role('button',name='Dodaj element wzoru '+str(i),exact=True).click()
   assert page.locator('#pg-collection-computed').inner_text().find('Metry * Stawka')>=0
   page.locator('#pg-collection-param').click();page.get_by_label('Nazwa parametru filtra 1',exact=True).fill('Minimum kosztu');page.get_by_label('Typ parametru filtra 1',exact=True).select_option('liczba')
   for i,o in enumerate(fixture['operations'],1):
    page.locator('#pg-collection-op').click();page.get_by_label('Działanie rejestru '+str(i),exact=True).select_option(o['op']);page.get_by_label('Źródło kroku rejestru '+str(i),exact=True).select_option(o['input'])
    if 'field' in o:page.get_by_label('Pole działania rejestru '+str(i),exact=True).select_option(o['field'])
    if 'parameter' in o:page.get_by_label('Parametr działania rejestru '+str(i),exact=True).select_option(o['parameter']);page.get_by_label('Porównanie rejestru '+str(i),exact=True).select_option(o['relation'])
    if 'direction' in o:page.get_by_label('Kierunek sortowania '+str(i),exact=True).select_option(o['direction'])
    if 'fields' in o:
     for field in o['fields']:
      label=({f'f{j}':v['label'] for j,v in enumerate(fixture['fields'],1)}|{f'c{j}':v['label'] for j,v in enumerate(fixture['computed'],1)})[field];page.get_by_label('Pokaż kolumnę '+label+' w kroku '+str(i),exact=True).check()
   for i,o in enumerate(fixture['outputs'],1):
    page.locator('#pg-collection-output').click();page.get_by_label('Nazwa wyniku rejestru '+str(i),exact=True).fill(o['label']);page.get_by_label('Źródło wyniku rejestru '+str(i),exact=True).select_option(o['ref']);page.get_by_label('Zapis wyniku rejestru '+str(i),exact=True).select_option(o['export'])
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only',rr.value.text();expect(page.locator('#pg-preview')).to_contain_text('Koszt = (Metry * Stawka)');expect(page.locator('#pg-preview')).to_contain_text('Koszt z dodatkiem = (Koszt * 1.1)')
   page.get_by_label('Nazwa pola wyliczanego 2',exact=True).fill('Zmienione pole');expect(page.locator('#pg-select')).to_be_hidden();page.get_by_label('Nazwa pola wyliczanego 2',exact=True).fill('Koszt z dodatkiem')
   with page.expect_response(response('manual')) as rr:page.locator('#pg-collection-manual').click()
   assert rr.value.json()['status']=='advisory_only'
   with page.expect_response(response('select')) as rr:page.locator('#pg-select').click()
   assert rr.value.json()['saved'] is False
   with page.expect_response(response('keep')) as rr:page.locator('#pg-keep').click()
   kept=rr.value.json();assert kept['anchor']['kind']==computed.KIND;mid=kept['id'];code,raw=api(url,'pilot070_program_download',{'id':mid});assert code==200 and computed.source_goal(raw)==expected
   with page.expect_download() as downloaded:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
   assert Path(downloaded.value.path()).read_bytes()==raw
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   stat,body=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert stat==200
   st=json.loads(body);assert st['status']=='source_ready' and st['apk_ready'] is False
   assert not errors and not external,(errors,external)
  finally:stop(p);browser.close()
  p,url=server(project,db,key,native)
  try:assert api(url,'pilot070_program_download',{'id':mid})==(200,raw)
  finally:stop(p)
  assert (project/'original.txt').read_bytes()==b'untouched'
  print(json.dumps({'actual_chromium':browser_version,'source_kind':computed.KIND,'source_sha':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'goal':expected,'restart_exact':True,'unauthorized_build_held':True,'no_sdk_apk_ready':False},ensure_ascii=False,sort_keys=True));
  print('PASS actual authenticated Chromium manual named tokens + calc graph field references, exact preview, stale form invalidated, opt-in review/keep/exact source download/restart, unchanged project; no inference/SDK signing',flush=True)
if __name__=='__main__':main()
