"""Inert actual system Edge fixture, synthetic localhost PhotoOnly backend; no worker/GLB/model."""
import os,sys,subprocess,re,queue,threading,hashlib,json,shutil,time
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
D=Path(__file__).parent;F=json.loads((D.parent/'locked-fixture.json').read_text());GOAL=F['goal'];FOLLOW=F['followups'];RETIRE=F['discard_followup'];NOTICE=F['selected_notice']
assert sys.platform=='win32' and os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_CONTEXT079_QA')=='1' and os.getenv('PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD')=='1'
from node_windows_pin070 import provision_local,verify_files
from geometry_package070 import verify_geometry_package,DEPS
import gui
nodezip,engine,edge,root=map(lambda x:Path(x).resolve(strict=True),sys.argv[1:]);assert edge.is_file() and edge.name.lower()=='msedge.exe';assert hashlib.sha256(edge.read_bytes()).hexdigest()=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
assert root.is_dir() and not any(root.iterdir()) and root.parent.name=='spatial-context079-native';app=Path(gui.__file__).resolve().parent;script=app/'geometry/geometry.mjs';assert script.read_bytes()==engine.read_bytes();verify_geometry_package(engine);assert not (script.parent/'package').exists() and not (script.parent/'node-runtime').exists()
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'synthetic-preserve');home=root/'home';home.mkdir();local=root/'localappdata';local.mkdir();appdata=root/'appdata';appdata.mkdir();dl=root/'downloads';dl.mkdir();db=root/'chat.sqlite';events=root/'audit.txt';out=root/'proof';out.mkdir();assert not events.exists()
CHILD=r'''
import sys,runpy,ipaddress,subprocess
from pathlib import Path
proof=Path(sys.argv.pop(1));node=Path(sys.argv.pop(1));
def audit(event,args):
 if event=='subprocess.Popen':
  executable,argv=args[:2];expected=[str(node),'--version'];ok=(executable is None or Path(executable).resolve()==node) and (list(argv)==expected if isinstance(argv,(list,tuple)) else argv==subprocess.list2cmdline(expected))
  if not ok:
   with proof.open('a',encoding='ascii') as f:f.write('blocked-child-attempt\n')
   raise AssertionError('unexpected subprocess; no worker allowed')
 elif event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyaddr','socket.gethostbyname'):
  host=args[1][0] if event in ('socket.connect','socket.bind') else args[0]
  try:local=ipaddress.ip_address(host).is_loopback
  except ValueError:local=False
  if not local:
   with proof.open('a',encoding='ascii') as f:f.write('blocked-network-attempt\n')
   raise AssertionError('nonloopback address')
 if event=='subprocess.Popen':
  with proof.open('a',encoding='ascii') as f:f.write('node-version-only\n')
sys.addaudithook(audit)
runpy.run_module('gui',run_name='__main__')
'''
children=[];stops=[];errors=[];external=[];downloads=[];browser_closed=False
(root/'native-started.json').write_text(json.dumps({'owned':True,'schema':'spatial-context079-native-started'}))
def stop(p):
 if p in children:
  if p.poll() is None:p.terminate()
  try:p.communicate(timeout=10)
  except subprocess.TimeoutExpired:p.kill();p.communicate(timeout=10);raise
  assert p.poll() is not None;children.remove(p);stops.append(p.pid)
def start():
 env={**os.environ,'LOCALAPPDATA':str(local),'APPDATA':str(appdata),'USERPROFILE':str(home),'HOME':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'};node=script.parent/'node-runtime/node.exe'
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(events),str(node),'--project',str(project),'--memory',str(db),'--port','18080','--photo-only','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env);children.append(p);q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
 try:
  url=q.get(timeout=30).decode().strip().split()[-1];assert re.fullmatch(r'http://127\.0\.0\.1:[0-9]+/#[A-Za-z0-9_-]+',url);return p,url
 except BaseException:stop(p);raise

def by(p,n):return p.locator('#geometry070-'+n)
def page(browser,url):
 origin=url.split('/#',1)[0];p=browser.new_page(accept_downloads=False);p.on('pageerror',lambda e:errors.append(type(e).__name__));p.on('dialog',lambda d:d.accept());p.on('download',lambda _:downloads.append('unexpected'));p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') or r.request.url.startswith(('data:','blob:')) else (external.append('nonloopback'),r.abort()));p.goto(url);expect(p.locator('#chat-input')).to_be_visible(timeout=30000);expect(p.locator('#session-help')).to_be_hidden();return p

def send(p,text,marker):
 p.locator('#chat-input').fill(text)
 with p.expect_response(lambda r:r.url.endswith('/api/chat_stream'),timeout=30000) as q:p.locator('#chat-send').click()
 assert q.value.status==200;expect(p.locator('#chat-history .bubble.user').last).to_contain_text(text);expect(p.locator('#chat-history .bubble.assistant').last).to_contain_text(marker,timeout=30000);expect(p.locator('#chat-send')).to_be_enabled()
def choose(p,mods):
 p.get_by_role('button',name='Kontynuuj ten sam cel',exact=True).click();expected=NOTICE+' · Cel: '+GOAL+' · Potwierdzone nawiązanie (bez uruchamiania): '+' • '.join(mods);expect(p.get_by_text(expected,exact=True)).to_be_visible(timeout=30000);expect(p.locator('#chat-send')).to_be_enabled()
def label(mods):return 'Cel z rozmowy: „'+GOAL+'”.'+(' Potwierdzone nawiązania: '+'; '.join('„'+m+'”' for m in mods)+'.' if mods else '')+' Parametry dobierasz ręcznie; nie zostały automatycznie odczytane ani zastosowane.'
def toggle(p):p.locator('#geometry070-panel > summary').click()
def open_form(p,expected):
 expect(by(p,'disable')).to_be_enabled(timeout=30000);p.locator('#geometry070-spatial > summary').click();expect(by(p,'spatial-goal')).to_have_text(expected,timeout=30000);expect(by(p,'spatial-parts').locator(':scope > fieldset')).to_have_count(0);expect(by(p,'spatial-contacts').locator(':scope > fieldset')).to_have_count(0);expect(by(p,'select')).to_be_hidden();expect(by(p,'save')).to_be_hidden()
def close_form(p):p.locator('#geometry070-spatial > summary').click();expect(by(p,'spatial-goal')).to_have_text('');
def count_files():assert not list(dl.iterdir()) and not list(root.rglob('*.glb')) and (project/'keep.txt').read_bytes()==b'synthetic-preserve' and [p.name for p in project.iterdir()]==['keep.txt']
proof={};start_time=time.monotonic()
try:
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=str(edge),headless=True,downloads_path=str(dl),args=['--disable-background-networking','--disable-component-update','--no-default-browser-check','--no-first-run'])
  try:
   proc,url=start();p=page(browser,url);toggle(p);expect(by(p,'status')).to_have_text('Brak potwierdzonego lokalnego silnika geometrii.');expect(by(p,'controls')).to_be_hidden();expect(by(p,'enable')).to_be_disabled();proof['runtime_absent_held']=True;p.close();stop(proc)
   package=script.parent/'package';package.mkdir()
   for name in DEPS:shutil.copyfile(engine.parent/'package'/name,package/name)
   verify_geometry_package(script);node=provision_local(nodezip,script.parent/'node-runtime');assert verify_files(node.parent)==node
   proc,url=start();p=page(browser,url);toggle(p);expect(by(p,'controls')).to_be_hidden();expect(by(p,'enable')).to_be_enabled();by(p,'enable').click();expect(by(p,'controls')).to_be_visible();open_form(p,F['manual_label']);close_form(p);toggle(p)
   send(p,GOAL,'Nie powstał model 3D');send(p,FOLLOW[0],'Ostatnie niezakończone polecenie');choose(p,FOLLOW[:1]);toggle(p);expect(by(p,'controls')).to_be_visible();open_form(p,label(FOLLOW[:1]));close_form(p);toggle(p)
   send(p,FOLLOW[1],'Ostatnie niezakończone polecenie');choose(p,FOLLOW);toggle(p);expect(by(p,'controls')).to_be_visible();open_form(p,label(FOLLOW));proof['two_exact_refinements']=True
   # Explicitly adding one default fieldset is a separate manual edit, not auto-application.
   by(p,'spatial-add').click();row=by(p,'spatial-parts').locator(':scope > fieldset');expect(row).to_have_count(1)
   for name,v in zip(['Nazwa prostej części','Szerokość / średnica (cm)','Głębokość prostopadłościanu (cm)','Wysokość (cm)'],F['manual_defaults']):expect(row.get_by_label(name,exact=True)).to_have_value(v)
   row.get_by_role('button',name='Usuń część',exact=True).click();expect(by(p,'spatial-parts').locator(':scope > fieldset')).to_have_count(0);proof['default_manual_fields']=True;close_form(p);toggle(p)
   send(p,RETIRE,'Ostatnie niezakończone polecenie');p.get_by_role('button',name='Zakończ ten cel',exact=True).click();expect(p.get_by_text('Zakończono niezrealizowany cel. Historia pozostała; niczego nie uruchomiono ani nie usunięto.',exact=True)).to_be_visible(timeout=30000);toggle(p);expect(by(p,'controls')).to_be_visible();open_form(p,F['manual_label']);close_form(p);by(p,'disable').click();expect(by(p,'controls')).to_be_hidden();proof['retired_and_disabled']=True
   p.close();stop(proc);count_files();assert not errors and not external and not downloads;assert not events.exists() or set(events.read_text().splitlines())<={'node-version-only'};assert time.monotonic()-start_time<240
  finally:
   browser.close();browser_closed=not browser.is_connected()
finally:
 for p in children[:]:stop(p)
 (root/'native-reaped.json').write_text(json.dumps({'owned':True,'pids':stops,'all_backend_children_reaped':not children,'browser_closed':browser_closed}))
assert len(stops)==2 and len(proof)==4 and browser_closed
proof.update({'status':'PASS_NATIVE_CONTEXT079','actual_worker_count':0,'actual_glb_count':0,'actual_model_count':0,'external_requests':len(external),'page_errors':len(errors),'owned_reaped':True,'elapsed_s':time.monotonic()-start_time,'old_saved_bytes_native_tested':False})
(out/'context-proof.json').write_text(json.dumps(proof,indent=2,sort_keys=True));print('PASS_NATIVE_CONTEXT079',flush=True)
