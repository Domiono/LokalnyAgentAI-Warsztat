"""Actual local Chromium UI, existing authenticated Bob localhost State and actual Node geometry. No model."""
import os,sys,subprocess,tempfile,pathlib,shutil,json,hashlib,time
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
D=pathlib.Path(__file__).parent;source=json.loads((D/'locked.json').read_text())[3]['spec'];goal='zrób model 3d dwuczęściowego podestu';CHILD=r'''
import sys,runpy,ipaddress,hashlib,subprocess
from pathlib import Path
events=Path(sys.argv.pop(1));node=Path(sys.argv.pop(1)).resolve();script=Path(sys.argv.pop(1)).resolve()
def audit(event,args):
 if event=='subprocess.Popen':
  exe=Path(args[0]).resolve();argv=args[1]
  assert exe==node, 'unexpected subprocess'
  def matches(a):
   expected=[str(node)]+a
   return list(argv)==expected if isinstance(argv,(list,tuple)) else argv==subprocess.list2cmdline(expected)
  if matches(['--version']):return
  assert matches(['--max-old-space-size=96',str(script)]), 'unexpected Node arguments'
  with events.open('a',encoding='ascii') as f:f.write('geometry-worker\n')
 elif event in ('socket.connect','socket.getaddrinfo','socket.gethostbyaddr','socket.gethostbyname'):
  host=args[1][0] if event=='socket.connect' else args[0]
  assert ipaddress.ip_address(host).is_loopback, 'nonloopback address'
sys.addaudithook(audit)
runpy.run_module('gui',run_name='__main__')
'''
def fill(p,row,q):
 row.get_by_label('Nazwa prostej części',exact=True).fill(q['id']);row.get_by_label('Kształt części',exact=True).select_option(q['shape']);row.get_by_label('Szerokość / średnica (cm)',exact=True).fill(str(q['dimensions'][0]));
 if q['shape']=='box':row.get_by_label('Głębokość prostopadłościanu (cm)',exact=True).fill(str(q['dimensions'][1]))
 row.get_by_label('Wysokość (cm)',exact=True).fill(str(q['dimensions'][2]))
 for name,vals in [('Środek części',q['center']),('Punkt obrotu względem części',q['pivot'])]:
  for axis,v in zip('XYZ',vals):row.get_by_label(name+' '+axis+' (cm)',exact=True).fill(str(v))
 for name,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],q['material']):row.get_by_label(name+' (0–100%)',exact=True).fill(str(v))
 for i,h in enumerate(q['holes']):
  row.get_by_role('button',name='Dodaj otwór przelotowy',exact=True).click();sub=row.locator('fieldset').nth(i);sub.get_by_label('Kształt otworu',exact=True).select_option(h['shape']);sub.get_by_label('Średnica / szerokość otworu (cm)',exact=True).fill(str(h['size'][0]));
  if h['shape']=='box':sub.get_by_label('Głębokość prostokątnego otworu (cm)',exact=True).fill(str(h['size'][1]))
  for axis,v in zip('XY',h['xy']):sub.get_by_label('Środek otworu '+axis+' (cm)',exact=True).fill(str(v))
def resp(p,action,click):
 with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_'+action),timeout=30000) as ans:click()
 assert ans.value.status==200,ans.value.text();return ans.value.json()
from node_windows_pin070 import provision_local,verify_files
from geometry_package070 import verify_geometry_package,DEPS
import gui
app=Path(gui.__file__).resolve().parent;script=app/'geometry/geometry.mjs';engine=Path(sys.argv[2]).resolve(strict=True)
assert sys.platform=='win32' and script.read_bytes()==engine.read_bytes()
verify_geometry_package(engine);package=script.parent/'package';package.mkdir()
for name in DEPS:shutil.copyfile(engine.parent/'package'/name,package/name)
verify_geometry_package(script);node=provision_local(Path(sys.argv[1]),script.parent/'node-runtime');assert verify_files(node.parent)==node
import queue,threading,base64
D=Path('result');D.mkdir(exist_ok=True)
def count(events):return events.read_text().splitlines() if events.exists() else []
def start(root,db,events):
 proc=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(events),str(node),str(script),'--project',str(root),'--memory',str(db),'--port','18080','--photo-only','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ)
 q=queue.Queue();threading.Thread(target=lambda:q.put(proc.stdout.readline()),daemon=True).start()
 try:url=q.get(timeout=25).decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:');return proc,url
 except BaseException:proc.terminate();proc.communicate(timeout=10);raise
def stop(proc):
 if proc.poll() is None:proc.terminate()
 try:proc.communicate(timeout=10)
 except subprocess.TimeoutExpired:proc.kill();proc.communicate(timeout=10);raise
def direct(p,url,action,data,status):
 result=p.evaluate("""async ([url,action,data])=>{const r=await fetch('/api/'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Agent-Token':url.split('#')[1]},body:JSON.stringify(data)});return [r.status,await r.json()]}""",[url,action,data]);assert result[0]==status;return result[1]
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 root=pathlib.Path(td)/'project';root.mkdir();(root/'keep.txt').write_bytes(b'preserved');db=Path(td)/'db.sqlite';events=Path(td)/'geometry-audit.txt';proc,url=start(root,db,events);browser=None
 try:
  origin=url.split('/#',1)[0];browser=pw.chromium.launch(headless=True);p=browser.new_page(accept_downloads=True);errors=[];external=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.route('**/*',lambda route:route.continue_() if route.request.url.startswith(origin+'/') or route.request.url.startswith(('data:','blob:')) else (external.append('nonloopback'),route.abort()));p.goto(url)
  # The production page strips the private URL fragment deliberately. Never reload
  # its now hashless URL; enter the synthetic goal through normal visible chat.
  expect(p.locator('#chat-input')).to_be_visible();expect(p.locator('#chat-send')).to_be_enabled()
  p.locator('#chat-input').fill(goal)
  with p.expect_response(lambda r:r.url.endswith('/api/chat_stream'),timeout=30000) as sent:p.locator('#chat-send').click()
  assert sent.value.status==200
  expect(p.locator('#chat-history .bubble.user').last).to_contain_text(goal,timeout=30000)
  expect(p.locator('#chat-history .bubble.assistant').last).to_contain_text('Nie powstał model 3D',timeout=30000)
  expect(p.locator('#chat-send')).to_be_enabled();expect(p.locator('#chat-page')).to_be_visible();expect(p.locator('#session-help')).to_be_hidden()
  assert count(events)==[];p.screenshot(path=str(D/'browser-visible-no-output.png'))
  p.locator('#geometry070-panel > summary').click();expect(p.locator('#geometry070-enable')).to_be_enabled();expect(p.locator('#geometry070-controls')).to_be_hidden();p.locator('#geometry070-enable').click();expect(p.locator('#geometry070-controls')).to_be_visible();p.locator('#geometry070-spatial > summary').click();expect(p.locator('#geometry070-spatial-goal')).to_contain_text(goal);p.screenshot(path=str(D/'browser-context.png'))
  for i,q in enumerate(source['parts']):p.locator('#geometry070-spatial-add').click();fill(p,p.locator('#geometry070-spatial-parts > fieldset').nth(i),q)
  for i,q in enumerate(source['contacts']):p.locator('#geometry070-spatial-contact').click();row=p.locator('#geometry070-spatial-contacts > fieldset').nth(i);row.get_by_label('Dolna część').select_option(q[0]);row.get_by_label('Górna część').select_option(q[1]);
  p.locator('#geometry070-spatial-prepare').scroll_into_view_if_needed();p.screenshot(path=str(D/'browser-typed-editor.png'));d=resp(p,'spatial_prepare',lambda:p.locator('#geometry070-spatial-prepare').click());assert d['saved'] is False and 'Ręcznie potwierdzone' in d['summary'];expect(p.locator('#geometry070-select')).to_be_visible();expect(p.locator('#geometry070-preview')).to_be_hidden();p.screenshot(path=str(D/'browser-review.png'));assert count(events)==[]
  # Explicit user edit invalidates exact old server draft and hides run action before new review.
  row=p.locator('#geometry070-spatial-parts > fieldset').nth(1)
  ret=resp(p,'discard',lambda:row.get_by_label('Szerokość / średnica (cm)',exact=True).fill('10'));assert ret['saved'] is False;direct(p,url,'pilot070_geometry_select',{'token':d['token'],'confirmation':True},400);assert count(events)==[];expect(p.locator('#geometry070-select')).to_be_hidden();d2=resp(p,'spatial_prepare',lambda:p.locator('#geometry070-spatial-prepare').click());assert d2['token']!=d['token'];expect(p.locator('#geometry070-select')).to_be_visible();r=resp(p,'select',lambda:p.locator('#geometry070-select').click());assert r['assembly'] and len(r['assembly_parts'])==2 and r['sha']=='f2a672aa4d770bfdd495dff2873a4e7d852f61eb7394e0a84d2b0d654b5f9a02' and base64.b64decode(r['preview64']).startswith(b'\x89PNG\r\n\x1a\n');assert count(events)==['geometry-worker']*2;expect(p.locator('#geometry070-preview')).to_be_visible();p.screenshot(path=str(D/'browser-preview.png'))
  with p.expect_download() as save:p.locator('#geometry070-save').click()
  raw=pathlib.Path(save.value.path()).read_bytes();assert hashlib.sha256(raw).hexdigest()==r['sha'];(D/'browser-edited.glb').write_bytes(raw);(D/'geometry-export-proof.json').write_text(json.dumps({'sha256':r['sha'],'length':len(raw),'parts':r['assembly_parts'],'preview_sha256':hashlib.sha256(base64.b64decode(r['preview64'])).hexdigest()},ensure_ascii=False));direct(p,url,'pilot070_geometry_export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400);p.locator('#geometry070-disable').click();expect(p.locator('#geometry070-controls')).to_be_hidden();p.close();stop(proc);proc,url=start(root,db,events);origin=url.split('/#',1)[0];p=browser.new_page();p.route('**/*',lambda rt:rt.continue_() if rt.request.url.startswith(origin+'/') or rt.request.url.startswith(('data:','blob:')) else (external.append('nonloopback'),rt.abort()));p.on('pageerror',lambda e:errors.append(str(e)));p.goto(url);p.locator('#geometry070-panel > summary').click();expect(p.locator('#geometry070-enable')).to_be_enabled();expect(p.locator('#geometry070-controls')).to_be_hidden();assert count(events)==['geometry-worker']*2;direct(p,url,'pilot070_geometry_export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400);assert not errors,errors;assert not external,external;assert list(root.iterdir())==[root/'keep.txt'] and (root/'keep.txt').read_bytes()==b'preserved';print('PASS actual Chromium existing Workshop compact cards, bound goal, old server draft discarded on edit, separate review/run/download, exact GLB',r['sha'],'zero external requests/no JS errors/project unchanged')
 except BaseException:
  # No full DOM, URL, token or cookies in failure proof; only actual visible state.
  try:
   state={k:p.locator(v).is_visible() for k,v in {'chat':'#chat-page','session_help':'#session-help','workshop_summary':'#geometry070-panel > summary','send':'#chat-send'}.items()}
   (D/'browser-first-failure-state.json').write_text(json.dumps(state,sort_keys=True))
   p.screenshot(path=str(D/'browser-first-failure.png'))
  except Exception:pass
  raise
 finally:
  if browser:browser.close()
  stop(proc)
