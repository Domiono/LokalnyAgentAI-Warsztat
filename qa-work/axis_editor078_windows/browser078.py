"""One disposable Windows actual Edge/Chromium UI+DPAPI test, no weights or user data."""
import os,sys,subprocess,pathlib,shutil,json,hashlib,time,queue,threading,base64,sqlite3,copy,struct,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
D=Path(__file__).parent;source=json.loads((D/'locked-native-fixture.json').read_text());spec=source['spec'];goal='zrób model 3d prostego stojaka ekspozycyjnego z dwoma poziomami';legacy=json.loads((D/'legacy-reference.json').read_text());reference=json.loads((D/'host-reference-expected.json').read_text())
assert hashlib.sha256((D/'locked-native-fixture.json').read_bytes()).hexdigest()==(sys.argv[5])
CHILD=r'''
import sys,runpy,ipaddress,subprocess
from pathlib import Path
events=Path(sys.argv.pop(1));node=Path(sys.argv.pop(1)).resolve();script=Path(sys.argv.pop(1)).resolve()
def audit(event,args):
 if event=='subprocess.Popen':
  executable,argv=args[:2]
  # Windows CPython sequence Popen actually reports executable=None with
  # exact serialized commandline. Never resolve None or accept an alternate.
  assert executable is None and sys.platform=='win32' or executable is not None and Path(executable).resolve()==node,'unexpected child executable'
  def matches(a):
   expected=[str(node)]+a
   return list(argv)==expected if isinstance(argv,(list,tuple)) else argv==subprocess.list2cmdline(expected)
  if matches(['--version']):return
  assert matches(['--max-old-space-size=96',str(script)]),'unexpected child arguments'
  with events.open('a',encoding='ascii') as f:f.write('geometry-worker\n')
 elif event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyaddr','socket.gethostbyname'):
  host=args[1][0] if event in ('socket.connect','socket.bind') else args[0]
  assert ipaddress.ip_address(host).is_loopback,'nonloopback address'
sys.addaudithook(audit)
runpy.run_module('gui',run_name='__main__')
'''
from node_windows_pin070 import provision_local,verify_files
from geometry_package070 import verify_geometry_package,DEPS
from private_experience070 import Dpapi
import gui
app=Path(gui.__file__).resolve().parent;script=app/'geometry/geometry.mjs';engine=Path(sys.argv[2]).resolve(strict=True)
assert sys.platform=='win32' and script.read_bytes()==engine.read_bytes() and Dpapi().available
verify_geometry_package(engine);package=script.parent/'package';package.mkdir()
for name in DEPS:shutil.copyfile(engine.parent/'package'/name,package/name)
verify_geometry_package(script);node=provision_local(Path(sys.argv[1]),script.parent/'node-runtime');assert verify_files(node.parent)==node
edge=Path(sys.argv[3]).resolve(strict=True);assert edge.name.lower()=='msedge.exe' and edge.is_file()
root=Path(sys.argv[4]).resolve(strict=True);assert root.is_dir() and root.parent.name=='axis-editor078-native';out=Path('result');out.mkdir(exist_ok=True)
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'preserved');db=root/'chat.sqlite';events=root/'geometry-audit.txt';user=root/'home';user.mkdir();local=root/'localappdata';local.mkdir();appdata=root/'appdata';appdata.mkdir();dl=root/'downloads';dl.mkdir()
children=[];stops=[]
(root/'native-started.json').write_text(json.dumps({'owned':True,'schema':'axis-editor078-native-native-started'}))
def count():return events.read_text().splitlines() if events.exists() else []
def start(localapp=local,chatdb=db,proj=project):
 env={**os.environ,'LOCALAPPDATA':str(localapp),'APPDATA':str(appdata),'USERPROFILE':str(user),'HOME':str(user),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
 proc=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(events),str(node),str(script),'--project',str(proj),'--memory',str(chatdb),'--port','18080','--photo-only','--no-browser'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env);children.append(proc)
 q=queue.Queue();threading.Thread(target=lambda:q.put(proc.stdout.readline()),daemon=True).start()
 try:
  url=q.get(timeout=30).decode().strip().split()[-1];assert re.fullmatch(r'http://127\.0\.0\.1:[0-9]+/#[A-Za-z0-9_-]+',url);return proc,url
 except BaseException:stop(proc);raise

def stop(proc):
 if proc in children:
  if proc.poll() is None:proc.terminate()
  try:proc.communicate(timeout=10)
  except subprocess.TimeoutExpired:proc.kill();proc.communicate(timeout=10);raise
  assert proc.poll() is not None;children.remove(proc);stops.append({'pid':proc.pid,'reaped':True})

def fill(row,q):
 row.get_by_label('Nazwa prostej części',exact=True).fill(q['id']);row.get_by_label('Kształt części',exact=True).select_option(q['shape']);row.get_by_label('Szerokość / średnica (cm)',exact=True).fill(str(q['dimensions'][0]));row.get_by_label('Głębokość prostopadłościanu (cm)',exact=True).fill(str(q['dimensions'][1]));row.get_by_label('Wysokość (cm)',exact=True).fill(str(q['dimensions'][2]))
 for name,vals in [('Środek części',q['center']),('Punkt obrotu względem części',q['pivot'])]:
  for axis,v in zip('XYZ',vals):row.get_by_label(name+' '+axis+' (cm)',exact=True).fill(str(v))
 for name,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],q['material']):row.get_by_label(name+' (0–100%)',exact=True).fill(str(v))
def resp(p,action,click,code=200):
 with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_'+action),timeout=30000) as ans:click()
 assert ans.value.status==code,(action,ans.value.status);return ans.value.json()
def reject(p,url,action,data,status=400,auth=True):
 result=p.evaluate("""async ([url,action,data,auth])=>{const r=await fetch('/api/pilot070_geometry_'+action,{method:'POST',headers:{'Content-Type':'application/json','X-Agent-Token':auth?url.split('#')[1]:'invalid'},body:JSON.stringify(data)});return r.status}""",[url,action,data,auth]);assert result==status,(action,result)
def by(p,n):return p.locator('#geometry070-'+n)
def click(p,n):by(p,n).click()
def confirm_yes(d):d.accept()
errors=[];external=[];downloads=[];trace=[]
def page(browser,url):
 origin=url.split('/#',1)[0];p=browser.new_page(accept_downloads=True);p.on('pageerror',lambda e:errors.append(type(e).__name__));p.on('dialog',confirm_yes);p.route('**/*',lambda r:r.continue_() if r.request.url.startswith(origin+'/') or r.request.url.startswith(('data:','blob:')) else (external.append('nonloopback'),r.abort()));p.goto(url);expect(p.locator('#chat-input')).to_be_visible();expect(p.locator('#session-help')).to_be_hidden();return p

def enable(p,saved_status=200,goal_text=goal):
 p.locator('#geometry070-panel > summary').click();expect(by(p,'controls')).to_be_hidden();expect(by(p,'enable')).to_be_enabled();resp(p,'enable',lambda:click(p,'enable'));expect(by(p,'controls')).to_be_visible();p.locator('#geometry070-spatial > summary').click();expect(by(p,'spatial-goal')).to_contain_text(goal_text,timeout=30000);p.locator('#geometry070-saved > summary').click();resp(p,'saved_enable',lambda:click(p,'saved-enable'),saved_status)

def send_goal(p,text=goal):
 p.locator('#chat-input').fill(text)
 with p.expect_response(lambda r:r.url.endswith('/api/chat_stream'),timeout=30000) as q:p.locator('#chat-send').click()
 assert q.value.status==200;expect(p.locator('#chat-history .bubble.user').last).to_contain_text(text);expect(p.locator('#chat-history .bubble.assistant').last).to_contain_text('Nie powstał model 3D',timeout=30000);expect(p.locator('#chat-send')).to_be_enabled()
def export(p,x,label):
 with p.expect_download(timeout=30000) as q:click(p,'saved-export')
 target=dl/(label+'.glb');assert not target.exists();q.value.save_as(target);raw=target.read_bytes();assert hashlib.sha256(raw).hexdigest()==x['sha'];downloads.append({'label':label,'sha256':x['sha'],'bytes':len(raw)});return raw

from audit_glb import audit as inspect_glb
def check_raw(raw,after):
 actual=inspect_glb(raw,source,after);want=reference['after' if after else 'before']
 assert actual['sha256']==want['sha256'] and all(v['mesh_sha_1um']==want['parts'][k]['mesh_sha_1um'] for k,v in actual['parts'].items())
 return actual
def field(loc,label):return loc.get_by_label(label,exact=True)
def hole_labels(axis):
 if axis=='z':return ['Średnica / szerokość otworu (cm)','Głębokość prostokątnego otworu (cm)','Środek otworu X (cm)','Środek otworu Y (cm)']
 u,v={'x':'YZ','y':'XZ'}[axis];return ['Średnica / wymiar otworu '+u+' (cm)','Wymiar prostokątnego otworu '+v+' (cm)','Środek otworu '+u+' (cm)','Środek otworu '+v+' (cm)']
def assert_blank(row,axis):
 for label in hole_labels(axis):expect(field(row,label)).to_have_value('')
def fill_spec(p,sp):
 for i,part in enumerate(sp['parts']):
  click(p,'spatial-add');row=by(p,'spatial-parts').locator(':scope > fieldset').nth(i);fill(row,part)
  for a in part['holes']:
   row.get_by_role('button',name='Dodaj otwór przelotowy',exact=True).click();h=row.locator('fieldset').last
   field(h,'Kształt otworu').select_option(a['shape']);axis=a.get('axis','z')
   if axis!='z':
    # Clear real pre-existing visible numbers when changing direction; same operation with X->Y.
    field(h,'Środek otworu X (cm)').fill('3')
    field(h,'Kierunek otworu').select_option('x');assert_blank(h,'x')
    if axis=='y':
     for lab,v in zip(hole_labels('x'),['7','5','2','3']):field(h,lab).fill(v)
     field(h,'Kierunek otworu').select_option('y');assert_blank(h,'y')
    trace.append('visible-axis-'+axis+'-cleared')
   coords=a.get('uv',a.get('xy'))
   for j,(lab,v) in enumerate(zip(hole_labels(axis),a['size']+coords)):
    if j==1 and a['shape']=='circle':continue
    field(h,lab).fill(str(v))
 for edge in sp['contacts']:
  click(p,'spatial-contact');row=by(p,'spatial-contacts').locator(':scope > fieldset').last;axis=edge[2] if len(edge)==3 else 'z';field(row,'Kierunek styku').select_option(axis)
  field(row,'Dolna część' if axis=='z' else 'Część po stronie mniejszej współrzędnej').select_option(edge[0]);field(row,'Górna część' if axis=='z' else 'Część po stronie większej współrzędnej').select_option(edge[1])
def visible_exact(p,sp):
 rows=by(p,'spatial-parts').locator(':scope > fieldset');expect(rows).to_have_count(len(sp['parts']))
 for i,part in enumerate(sp['parts']):
  row=rows.nth(i);expect(field(row,'Nazwa prostej części')).to_have_value(part['id'])
  expect(field(row,'Kształt części')).to_have_value(part['shape'])
  for lab,v in zip(['Szerokość / średnica (cm)','Głębokość prostopadłościanu (cm)','Wysokość (cm)'],part['dimensions']):expect(field(row,lab)).to_have_value(str(v))
  for lab,values in [('Środek części',part['center']),('Punkt obrotu względem części',part['pivot'])]:
   for a,v in zip('XYZ',values):expect(field(row,lab+' '+a+' (cm)')).to_have_value(str(v))
  for lab,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],part['material']):expect(field(row,lab+' (0–100%)')).to_have_value(str(v))
  hs=row.locator('fieldset');expect(hs).to_have_count(len(part['holes']))
  for j,a in enumerate(part['holes']):
   hole=hs.nth(j);axis=a.get('axis','z');expect(field(hole,'Kierunek otworu')).to_have_value(axis);expect(field(hole,'Kształt otworu')).to_have_value(a['shape'])
   for k,(lab,v) in enumerate(zip(hole_labels(axis),a['size']+a.get('uv',a.get('xy')))):
    if k==1 and a['shape']=='circle':continue
    expect(field(hole,lab)).to_have_value(str(v))
 cs=by(p,'spatial-contacts').locator(':scope > fieldset');expect(cs).to_have_count(len(sp['contacts']))
 for i,e in enumerate(sp['contacts']):
  row=cs.nth(i);axis=e[2] if len(e)==3 else 'z';expect(field(row,'Kierunek styku')).to_have_value(axis)
  expect(field(row,'Dolna część' if axis=='z' else 'Część po stronie mniejszej współrzędnej')).to_have_value(e[0]);expect(field(row,'Górna część' if axis=='z' else 'Część po stronie większej współrzędnej')).to_have_value(e[1])
def recorded(p,action,control,want,code=200):
 with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_'+action),timeout=30000) as ans:click(p,control)
 assert ans.value.status==code,(action,ans.value.status);payload=ans.value.request.post_data_json
 assert payload.get('spec')==want and payload.get('confirmation') is True
 return ans.value.json()
def changed(p):
 row=by(p,'spatial-parts').locator(':scope > fieldset').nth(1);field(row,'Metaliczność (0–100%)').fill('65');field(row,'Punkt obrotu względem części X (cm)').fill('1')
def saved_prepare(p,want,count_expected):
 changed(p);x=recorded(p,'saved_prepare','saved-prepare',want);assert not x['saved'] and len(count())==count_expected;expect(by(p,'saved-run')).to_be_visible();expect(by(p,'saved-preview')).to_be_hidden();return x
def saved_run(p,n):
 x=resp(p,'saved_run',lambda:click(p,'saved-run'));assert x['computed_parts']==['czesc2'] and not x['saved'] and len(count())==n;expect(by(p,'saved-preview')).to_be_visible();assert base64.b64decode(x['preview64']).startswith(b'\x89PNG\r\n\x1a\n');return x
def copydb(src,dst):
 a=sqlite3.connect(src);b=sqlite3.connect(dst);a.backup(b);a.close();b.close()
def versions(file):
 con=sqlite3.connect(file)
 try:return con.execute('SELECT count(*) FROM versions').fetchone()[0],con.execute('SELECT count(*) FROM heads').fetchone()[0]
 finally:con.close()
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=str(edge),downloads_path=str(dl),args=['--disable-background-networking','--disable-component-update','--no-first-run']);proc=None;p=None
 try:
  proc,url=start();p=page(browser,url);send_goal(p);assert count()==[];enable(p);assert count()==[];fill_spec(p,spec);visible_exact(p,spec)
  d=recorded(p,'spatial_prepare','spatial-prepare',spec);assert not d['saved'] and count()==[];expect(by(p,'summary')).to_contain_text('Kontrola wzdłuż X');expect(by(p,'summary')).to_contain_text('Kontrola wzdłuż Y')
  r=resp(p,'select',lambda:click(p,'select'));assert len(count())==3 and r['assembly'];expect(by(p,'preview')).to_be_visible();x=resp(p,'saved_adopt',lambda:click(p,'saved-adopt'));assert x['sha']==r['sha'] and x['saved'] and not x['can_undo'] and x['spec']==spec;reject(p,url,'saved_adopt',{'token':r['token'],'sha':r['sha'],'confirmation':True});a=export(p,x,'original');ma=check_raw(a,False)
  cur=resp(p,'saved_current',lambda:click(p,'saved-current'));assert cur['version']==x['version'] and cur['spec']==spec;visible_exact(p,spec)
  want=copy.deepcopy(spec);want['parts'][1]['material']=source['revision']['material'];want['parts'][1]['pivot']=source['revision']['pivot']
  draft=saved_prepare(p,want,3);resp(p,'saved_discard',lambda:click(p,'saved-discard'));visible_exact(p,spec);assert export(p,x,'draft-cancel')==a and len(count())==3
  saved_prepare(p,want,3);r=saved_run(p,4);reject(p,url,'saved_discard',{'token':draft['token'],'confirmation':True});expect(by(p,'saved-preview')).to_be_visible();resp(p,'saved_discard',lambda:click(p,'saved-discard'));visible_exact(p,spec);assert export(p,x,'preview-cancel')==a and len(count())==4
  saved_prepare(p,want,4);r=saved_run(p,5);y=resp(p,'saved_keep',lambda:click(p,'saved-keep'));assert y['saved'] and y['can_undo'] and y['sha']==r['sha'] and y['spec']==want;reject(p,url,'saved_keep',{'token':r['token'],'sha':r['sha'],'confirmation':True});b=export(p,y,'revised');mb=check_raw(b,True);assert a!=b and ma['parts']['czesc1']==mb['parts']['czesc1'] and ma['parts']['czesc3']==mb['parts']['czesc3'];visible_exact(p,want);trace.append('visible-mixed-adopt-draft-preview-cancel-keep');p.close();stop(proc);proc=None
  dbpath=local/'LocalAgentAI/private-agent070/spatial-revision076.sqlite';con=sqlite3.connect(dbpath);phase,envelope=con.execute('SELECT phase,envelope FROM key_state').fetchone();prefix=b'BobAI/spatial-revision076/protected-key/1\0';assert phase=='enabled' and isinstance(envelope,bytes) and prefix not in envelope;plain=Dpapi().unprotect(envelope);assert plain.startswith(prefix) and len(plain)==len(prefix)+32;del plain,envelope;con.close();assert versions(dbpath)==(2,1);trace.append('actual-dpapi-purpose')
  proc,url=start();p=page(browser,url);expect(p.locator('#chat-history .bubble.user').last).to_contain_text(goal,timeout=30000);enable(p);cur=resp(p,'saved_current',lambda:click(p,'saved-current'));assert cur['version']==y['version'] and cur['spec']==want;visible_exact(p,want);assert export(p,cur,'restarted-revised')==b;reject(p,url,'saved_export',{'version':x['version'],'sha':x['sha'],'confirmation':True});undo=resp(p,'saved_undo',lambda:click(p,'saved-undo'));assert undo['version']==x['version'] and undo['spec']==spec;visible_exact(p,spec);assert export(p,undo,'undone')==a and len(count())==5;trace.append('same-owner-restart-rehydrate-undo-exact');p.close();stop(proc);proc=None;assert versions(dbpath)==(2,1)
  # Tamper only a separate synthetic copy of this fixture's owned protected store.
  original_db=hashlib.sha256(dbpath.read_bytes()).hexdigest();loc=root/'tamper-head';dst=loc/'LocalAgentAI/private-agent070';dst.mkdir(parents=True);copydb(dbpath,dst/dbpath.name);con=sqlite3.connect(dst/dbpath.name);con.execute('UPDATE heads SET epoch=epoch+1');con.commit();con.close()
  proc,url=start(localapp=loc);p=page(browser,url);expect(p.locator('#chat-history .bubble.user').last).to_contain_text(goal,timeout=30000);enable(p);resp(p,'saved_current',lambda:click(p,'saved-current'),400);assert len(count())==5;p.close();stop(proc);proc=None;assert versions(dst/dbpath.name)==(2,1) and hashlib.sha256(dbpath.read_bytes()).hexdigest()==original_db;trace.append('tampered-copy-held-original-unchanged')
  # Actual new visible chat goal creates a different owner. Old version stays retained; no implicit adoption.
  second='zrób model 3d nowego testowego podestu z trzema wymiarami';proc,url=start();p=page(browser,url);send_goal(p,second);enable(p,goal_text=second);resp(p,'saved_current',lambda:click(p,'saved-current'),400);assert len(count())==5;trace.append('different-owner-held')
  fill_spec(p,legacy['spec']);visible_exact(p,legacy['spec']);d=recorded(p,'spatial_prepare','spatial-prepare',legacy['spec']);assert not d['saved'] and len(count())==5;r=resp(p,'select',lambda:click(p,'select'));assert r['assembly'] and len(count())==7;x2=resp(p,'saved_adopt',lambda:click(p,'saved-adopt'));assert x2['spec']==legacy['spec'] and x2['sha']==legacy['sha256'] and not x2['can_undo'];c=export(p,x2,'legacy-exact');assert hashlib.sha256(c).hexdigest()==legacy['sha256'];trace.append('old-Z-visible-raw-byte-parity');p.close();stop(proc);proc=None
  assert versions(dbpath)==(3,2) and count()==['geometry-worker']*7 and not errors and not external and list(project.iterdir())==[project/'keep.txt'] and (project/'keep.txt').read_bytes()==b'preserved'
  assert all(hashlib.sha256((dl/(v['label']+'.glb')).read_bytes()).hexdigest()==v['sha256'] for v in downloads)
  (out/'native-proof078.json').write_text(json.dumps({'status':'PASS_ACTUAL_WINDOWS_DPAPI_AXIS_EDITOR078','actual_dpapi':True,'actual_user_actions':trace,'worker_count':len(count()),'external_requests':len(external),'page_errors':len(errors),'downloads':downloads,'mesh':[ma,mb],'child_cleanup':stops,'project_unchanged':True,'no_weights':True,'protected_versions':3,'protected_scopes':2,'visible_old_Z_sha':legacy['sha256'],'all_exports_unchanged':True,'native_fixture_manual_typed_only':True},indent=2,sort_keys=True));print('PASS_ACTUAL_WINDOWS_DPAPI_AXIS_EDITOR078',flush=True)
 except BaseException:
  try:(out/'first-failure078.json').write_text(json.dumps({'phase':trace,'worker_count':len(count()),'visible':{k:by(p,k).is_visible() for k in ('panel','controls','saved','saved-preview','saved-summary')} if p else {},'children':stops},sort_keys=True))
  except Exception:pass
  raise
 finally:
  browser.close()
  for proc in list(children):stop(proc)
  assert not children
  (root/'native-reaped.json').write_text(json.dumps({'browser_closed':True,'children':stops,'all_reaped':True},sort_keys=True))
