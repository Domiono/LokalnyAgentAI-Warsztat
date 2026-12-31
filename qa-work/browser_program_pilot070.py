"""Actual local authenticated GUI; Windows run with --native-dpapi (no key inject)."""
import sys,os,subprocess,tempfile,hashlib,zipfile,io,json,urllib.request,urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
CHILD=r'''
import sys,os
from pathlib import Path
from agent import Workspace,Memory
from gui import State,serve
class NoModel:
 def is_ready(self):return False
 def complete(self,*arg):raise AssertionError()
root=Path(sys.argv[1]);m=Memory(sys.argv[2]);s=State(Workspace(root),m,NoModel())
if sys.argv[3]=="synthetic":
 key=sys.stdin.buffer.read(32)
 s._program070_host_key_provider=lambda *x:key
serve(s,no_browser=True)
'''
def server(root,db,key,native):
 env=dict(os.environ);private=db.parent.resolve(strict=True)/'private-localappdata';private.mkdir(exist_ok=True)
 env['LOCALAPPDATA']=str(private.resolve(strict=True))
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db),'native' if native else 'synthetic'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 if not native:p.stdin.write(key);p.stdin.flush()
 p.stdin.close();url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:'),url
 return p,url
def stop(p):
 p.terminate()
 try:p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
 p.stdout.close();p.stderr.close()
def api(url,action,value,authorized=True):
 address,key=url.split('#');headers={'Content-Type':'application/json'}
 if authorized:headers['X-Agent-Token']=key
 try:
  with urllib.request.urlopen(urllib.request.Request(address+'api/'+action,json.dumps(value).encode(),headers=headers),timeout=120) as r:return r.status,r.read()
 except urllib.error.HTTPError as e:return e.code,e.read()
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  work=Path(td).resolve(strict=True);root=work/'project';root.mkdir();(root/'original.txt').write_bytes(b'untouched');db=work/'memory.db';key=os.urandom(32)
  opt={'headless':True}
  if os.getenv('BOB_PILOT070_CHROMIUM'):opt['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opt)
  p,url=server(root,db,key,native)
  try:
   assert api(url,'pilot070_program_status',{},False)[0]==403
   page=browser.new_page(accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
   def exact_response(suffix):
    return lambda r:r.request.method=='POST' and r.url.endswith('/api/pilot070_program_'+suffix)
   with page.expect_response(exact_response('status')) as response:page.locator('#pg070 > summary').click()
   observed=response.value;assert observed.status==200 and observed.json()=={'enabled':False,'saved':[]},(observed.status,observed.text())
   expect(page.locator('#pg-enable')).to_be_visible();expect(page.locator('#pg-enable')).to_be_enabled()
   with page.expect_response(exact_response('enable')) as response:page.locator('#pg-enable').click()
   accepted=response.value;assert accepted.status==200 and accepted.json()=={'enabled':True,'saved':[]},(accepted.status,accepted.text(),page.locator('#pg-status').inner_text())
   expect(page.locator('#pg-controls')).to_be_visible()
   expect(page.locator('#pg-status')).to_have_text('Test lokalny włączony.')
   page.locator('#pg-goal').fill('Policz przejechane kilometry w miesiącu.');page.locator('#pg-prepare').click();expect(page.locator('#pg-form')).to_be_visible()
   page.locator('#pg-title').fill('Dystans miesięczny')
   for k,v in {'Nazwa pola 1':'Liczba dni','Minimum pola 1':'1','Maksimum pola 1':'30','Nazwa pola 2':'Kilometry dziennie','Maksimum pola 2':'1000'}.items():page.get_by_role('textbox',name=k,exact=True).fill(v)
   page.get_by_role('checkbox',name='Całkowite pole 1',exact=True).check();page.locator('#pg-op').click()
   page.get_by_role('textbox',name='Nazwa działania 1',exact=True).fill('Kilometry razem');page.get_by_label('Operator działania 1',exact=True).select_option('*');page.get_by_label('Drugie pole działania 1',exact=True).select_option('p2')
   page.locator('#pg-manual').click();expect(page.locator('#pg-preview')).to_contain_text('Kilometry razem = Liczba dni*Kilometry dziennie')
   page.locator('#pg-select').click();expect(page.locator('#pg-keep')).to_be_visible();assert json.loads(api(url,'pilot070_program_status',{})[1])['saved']==[]
   page.locator('#pg-discard').click();expect(page.locator('#pg-status')).to_have_text('Plan odrzucony.')
   page.locator('#pg-manual').click();page.locator('#pg-select').click();page.locator('#pg-keep').click();expect(page.locator('#pg-status')).to_have_text('Źródła zachowane.')
   ids=json.loads(api(url,'pilot070_program_status',{})[1])['saved'];assert len(ids)==1
   code,raw=api(url,'pilot070_program_download',{'id':ids[0]});assert code==200
   from flow_program070 import source_goal
   g=source_goal(raw);assert g['title']=='Dystans miesięczny'
   with page.expect_download() as downloaded:page.get_by_role('button',name='Pobierz źródła ZIP · '+str(ids[0]),exact=True).click()
   assert Path(downloaded.value.path()).read_bytes()==raw
   with zipfile.ZipFile(io.BytesIO(raw)) as z:(work/'app.html').write_bytes(z.read('assets/app.html'))
   pg=browser.new_page();pg.goto((work/'app.html').as_uri());pg.get_by_role('textbox',name='Liczba dni',exact=True).fill('9');pg.get_by_role('textbox',name='Kilometry dziennie',exact=True).fill('15');pg.get_by_role('button',name='Oblicz',exact=True).click();expect(pg.locator('#result')).to_have_text('Kilometry razem: 135');pg.close()
   assert not errors,errors;page.close();print('PASS browser form/preview/discard/explicit source creation/keep/exact download and actual generated Chromium 135',flush=True)
   if native:
    code,built=api(url,'pilot070_program_build',{'id':ids[0],'confirmation':True});assert code==200
    with zipfile.ZipFile(io.BytesIO(built)) as z:
     proof=json.loads(z.read('build-proof.json'));assert proof['source_sha']==hashlib.sha256(raw).hexdigest() and proof['signature_verified'] and proof['test_key_ephemeral']
  finally:stop(p)
  p,url=server(root,db,key,native)
  try:assert api(url,'pilot070_program_download',{'id':ids[0]})==(200,raw)
  finally:stop(p);browser.close()
  assert {x.name:x.read_bytes() for x in root.iterdir()}=={'original.txt':b'untouched'}
  print('PASS restart source exact and original unchanged; native DPAPI '+str(native),flush=True)
if __name__=='__main__':main()
