"""One disposable Windows actual Edge/Chromium UI+DPAPI test, no weights or user data."""
import os,sys,subprocess,pathlib,shutil,json,hashlib,time,queue,threading,base64,sqlite3,copy,struct,re
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
D=Path(__file__).parent;source=json.loads((D/'locked-third.json').read_text());goal=source['goal'];spec=source['spec']
assert hashlib.sha256((D/'locked-third.json').read_bytes()).hexdigest()==(sys.argv[5])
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
edge=Path(sys.argv[3]).resolve(strict=True);assert edge.name.lower() in ('msedge.exe','chrome.exe') and edge.is_file()
root=Path(sys.argv[4]).resolve(strict=True);assert root.is_dir() and root.parent.name=='saved-spatial076';out=Path('result');out.mkdir(exist_ok=True)
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'preserved');db=root/'chat.sqlite';events=root/'geometry-audit.txt';user=root/'home';user.mkdir();local=root/'localappdata';local.mkdir();appdata=root/'appdata';appdata.mkdir();dl=root/'downloads';dl.mkdir()
children=[];stops=[]
(root/'native-started.json').write_text(json.dumps({'owned':True,'schema':'saved-spatial076-native-started'}))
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

def send_goal(p):
 p.locator('#chat-input').fill(goal)
 with p.expect_response(lambda r:r.url.endswith('/api/chat_stream'),timeout=30000) as q:p.locator('#chat-send').click()
 assert q.value.status==200;expect(p.locator('#chat-history .bubble.user').last).to_contain_text(goal);expect(p.locator('#chat-history .bubble.assistant').last).to_contain_text('Nie powstał model 3D',timeout=30000);expect(p.locator('#chat-send')).to_be_enabled()
def export(p,x,label):
 with p.expect_download(timeout=30000) as q:click(p,'saved-export')
 target=dl/(label+'.glb');assert not target.exists();q.value.save_as(target);raw=target.read_bytes();assert hashlib.sha256(raw).hexdigest()==x['sha'];downloads.append({'label':label,'sha256':x['sha'],'bytes':len(raw)});return raw

def verify_raw(raw,expected,spec_now):
 assert hashlib.sha256(raw).hexdigest()==expected and raw[:4]==b'glTF';length=struct.unpack_from('<I',raw,12)[0];j=json.loads(raw[20:20+length]);buf=raw[28+length:];assert [x['name'] for x in j['nodes']]==[r['id'] for r in spec_now['parts']]
 result={}
 for n,row in zip(j['nodes'],spec_now['parts']):
  prim=j['meshes'][n['mesh']]['primitives'][0];a=j['accessors'][prim['attributes']['POSITION']];b=j['accessors'][prim['indices']];v=j['bufferViews'][a['bufferView']];f=j['bufferViews'][b['bufferView']];vb=buf[v['byteOffset']:v['byteOffset']+v['byteLength']];fb=buf[f['byteOffset']:f['byteOffset']+f['byteLength']];vertices=list(struct.iter_unpack('<fff',vb));faces=list(struct.iter_unpack('<III',fb));assert len(vertices)==a['count'] and len(faces)*3==b['count'];edges={};vol=0.
  for x,y,z in faces:
   assert x!=y and y!=z and x!=z and max(x,y,z)<len(vertices);u,w,t=vertices[x],vertices[y],vertices[z];vol+=(u[0]*(w[1]*t[2]-w[2]*t[1])+u[1]*(w[2]*t[0]-w[0]*t[2])+u[2]*(w[0]*t[1]-w[1]*t[0]))/6
   for e in ((x,y),(y,z),(z,x)):edges[e]=edges.get(e,0)+1
  assert vol>0 and all(c==1 and edges.get((y,x))==1 for (x,y),c in edges.items());genus=1-(len(vertices)-len(edges)/2+len(faces))/2;assert genus==len(row['holes']);expect_vol=(row['dimensions'][0]*row['dimensions'][1]-sum(h['size'][0]*h['size'][1] for h in row['holes']))*row['dimensions'][2];assert abs(vol*1e6-expect_vol)<.02
  off=n['translation'];world=[(a[0]+off[0],-(a[2]+off[2]),a[1]+off[1]) for a in vertices];bounds=[[fun(q[i] for q in world) for i in range(3)] for fun in (min,max)];want=[[(c+s*w/2)/100 for c,w in zip(row['center'],row['dimensions'])] for s in (-1,1)];assert all(abs(a-b)<2e-6 for a,b in zip(sum(bounds,[]),sum(want,[])));assert all(abs(a-b)<2e-6 for a,b in zip([off[0],-off[2],off[1]],[(a+b)/100 for a,b in zip(row['center'],row['pivot'])]));mat=j['materials'][prim['material']]['pbrMetallicRoughness'];assert all(abs(a-b/100)<2e-6 for a,b in zip(mat['baseColorFactor'][:3]+[mat['metallicFactor'],mat['roughnessFactor']],row['material']))
  def intersections(x,y):
   hits=[]
   for i,j,k in faces:
    a,b,c=world[i],world[j],world[k];det=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(det)<1e-14:continue
    u=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/det;v=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/det
    if u>=-1e-8 and v>=-1e-8 and u+v<=1+1e-8:hits.append(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]))
   return hits
  contact=[]
  for x,y in ((-.06,-.04),(.07,-.04),(.06,.04)):
   hits=intersections(x,y);assert hits and abs((max(hits) if row['id']=='plinth' else min(hits))-.04)<2e-6;contact.append(True)
  rays=[]
  for hole in row['holes']:
   w,d=hole['size'];x,y=hole['xy'];cx,cy,_=row['center']
   for dx,dy in ((0,0),(.45*w,0),(-.45*w,0),(0,.45*d),(0,-.45*d),(.55*w,0)):
    hit=bool(intersections((cx+x+dx)/100,(cy+y+dy)/100));assert hit==(dx==.55*w);rays.append(hit)
  result[row['id']]={'volume_cm3':vol*1e6,'genus':genus,'triangles':len(faces),'vertex_sha256':hashlib.sha256(vb).hexdigest(),'index_sha256':hashlib.sha256(fb).hexdigest(),'material':mat,'translation':off,'bounds':bounds,'contact_rays':contact,'opening_rays':rays}
 assert abs(result['plinth']['bounds'][1][2]-result['top']['bounds'][0][2])<2e-6
 return result

def modify_first(p):
 row=by(p,'spatial-parts').locator(':scope > fieldset').nth(1);row.get_by_label('Szerokość / średnica (cm)',exact=True).fill('24');row.get_by_label('Głębokość prostopadłościanu (cm)',exact=True).fill('16')
 for label,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],[60,64,69,90,35]):row.get_by_label(label+' (0–100%)',exact=True).fill(str(v))
def modify_second(p):
 row=by(p,'spatial-parts').locator(':scope > fieldset').nth(1);row.get_by_role('button',name='Dodaj otwór przelotowy',exact=True).click();sub=row.locator('fieldset').last;sub.get_by_label('Kształt otworu',exact=True).select_option('box');sub.get_by_label('Średnica / szerokość otworu (cm)',exact=True).fill('6');sub.get_by_label('Głębokość prostokątnego otworu (cm)',exact=True).fill('6');sub.get_by_label('Środek otworu X (cm)',exact=True).fill('-4');sub.get_by_label('Środek otworu Y (cm)',exact=True).fill('2')
def revised(p,url,mod,discard=False):
 before=len(count());mod(p);d=resp(p,'saved_prepare',lambda:click(p,'saved-prepare'));assert not d['saved'] and len(count())==before;expect(by(p,'saved-run')).to_be_visible();expect(by(p,'saved-preview')).to_be_hidden();r=resp(p,'saved_run',lambda:click(p,'saved-run'));assert r['computed_parts']==['top'] and not r['saved'] and len(count())==before+1;expect(by(p,'saved-preview')).to_be_visible();assert base64.b64decode(r['preview64']).startswith(b'\x89PNG\r\n\x1a\n');reject(p,url,'saved_discard',{'token':'f'*64,'confirmation':True});
 if discard:resp(p,'saved_discard',lambda:click(p,'saved-discard'));expect(by(p,'saved-preview')).to_be_hidden();return None
 x=resp(p,'saved_keep',lambda:click(p,'saved-keep'));assert x['saved'] and x['can_undo'] and x['sha']==r['sha'];reject(p,url,'saved_keep',{'token':r['token'],'sha':r['sha'],'confirmation':True});return x

def copydb(src,dst):
 a=sqlite3.connect(src);b=sqlite3.connect(dst);a.backup(b);a.close();b.close()

with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=str(edge),downloads_path=str(dl),args=['--disable-background-networking','--disable-component-update','--no-first-run']);proc=None;p=None
 try:
  proc,url=start();p=page(browser,url);send_goal(p);assert count()==[];enable(p);assert count()==[]
  for i,q in enumerate(spec['parts']):click(p,'spatial-add');fill(by(p,'spatial-parts').locator(':scope > fieldset').nth(i),q)
  for i,q in enumerate(spec['contacts']):click(p,'spatial-contact');row=by(p,'spatial-contacts').locator(':scope > fieldset').nth(i);row.get_by_label('Dolna część').select_option(q[0]);row.get_by_label('Górna część').select_option(q[1]);
  d=resp(p,'spatial_prepare',lambda:click(p,'spatial-prepare'));assert not d['saved'] and count()==[];r=resp(p,'select',lambda:click(p,'select'));assert len(count())==2 and r['assembly'];expect(by(p,'preview')).to_be_visible();x=resp(p,'saved_adopt',lambda:click(p,'saved-adopt'));assert x['sha']==r['sha'] and x['saved'] and not x['can_undo'] and len(count())==2;reject(p,url,'saved_adopt',{'token':r['token'],'sha':r['sha'],'confirmation':True});expect(by(p,'saved-summary')).to_contain_text('Zachowany model');a=export(p,x,'original');assert x['sha']=='a0aa80dd9bdf2801e1f0c308cae7eca8adb1a67af13c6b3daa655b38dbd97465';ma=verify_raw(a,x['sha'],spec);resp(p,'saved_current',lambda:click(p,'saved-current'));revised(p,url,modify_first,discard=True);assert export(p,x,'cancel-original')==a and len(count())==3
  y=revised(p,url,modify_first);b=export(p,y,'revised1');assert y['sha']=='abb96324563ba2e6541f20c424d77205b6909fcd5b54cc3f56c7b4a94fe1f745';mb=verify_raw(b,y['sha'],y['spec']);assert ma['plinth']==mb['plinth'] and a!=b;assert len(count())==4;trace.append('adopt-cancel-revise1');p.close();stop(proc);proc=None
  # Actual real Windows DPAPI unprotect roundtrip of only synthetic app-private envelope.
  dbpath=local/'LocalAgentAI/private-agent070/spatial-revision076.sqlite';con=sqlite3.connect(dbpath);phase,envelope=con.execute('SELECT phase,envelope FROM key_state').fetchone();assert phase=='enabled' and isinstance(envelope,bytes) and b'BobAI/spatial-revision076/protected-key/1' not in envelope;plain=Dpapi().unprotect(envelope);assert plain.startswith(b'BobAI/spatial-revision076/protected-key/1\0') and len(plain)==len(b'BobAI/spatial-revision076/protected-key/1\0')+32;del plain,envelope;assert con.execute('SELECT count(*) FROM versions').fetchone()[0]==2;con.close();trace.append('actual-dpapi-purpose')
  proc,url=start();p=page(browser,url);# Same saved history; avoid reloading stripped token or submitting again.
  expect(p.locator('#chat-history .bubble.user').last).to_contain_text(goal,timeout=30000);enable(p);cur=resp(p,'saved_current',lambda:click(p,'saved-current'));assert cur['version']==y['version'];assert export(p,cur,'restart-revised1')==b;reject(p,url,'saved_export',{'version':x['version'],'sha':x['sha'],'confirmation':True});reject(p,url,'saved_current',{},403,False)
  z=revised(p,url,modify_second);c=export(p,z,'revised2');assert z['sha']=='3281f27857ae98c62f6fbd1e55a7d4d96920f0257ade55697166623138464875';mc=verify_raw(c,z['sha'],z['spec']);assert ma['plinth']==mc['plinth'] and c!=b;assert len(count())==5
  undo=resp(p,'saved_undo',lambda:click(p,'saved-undo'));assert undo['version']==y['version'] and export(p,undo,'undo1')==b;undo=resp(p,'saved_undo',lambda:click(p,'saved-undo'));assert undo['version']==x['version'] and export(p,undo,'undo2')==a;assert len(count())==5;trace.append('restart-revise2-undo2');p.close();stop(proc);proc=None
  # Different project with same preserved synthetic chat DB cannot select saved model.
  foreign=root/'foreign-project';foreign.mkdir();proc,url=start(proj=foreign);p=page(browser,url);enable(p,goal_text='Ręcznie zdefiniowany zestaw części');resp(p,'saved_current',lambda:click(p,'saved-current'),400);p.close();stop(proc);proc=None;trace.append('foreign-project-held')
  # Clone only owned synthetic DB for tampering; original saved bytes remain intact.
  original_db=hashlib.sha256(dbpath.read_bytes()).hexdigest()
  for mode in ('head_epoch','key_missing'):
   loc=root/('tamper-'+mode);dst=loc/'LocalAgentAI/private-agent070';dst.mkdir(parents=True);copydb(dbpath,dst/dbpath.name);q=sqlite3.connect(dst/dbpath.name);q.execute('UPDATE heads SET epoch=epoch+1' if mode=='head_epoch' else 'DELETE FROM key_state');q.commit();q.close();proc,url=start(localapp=loc);p=page(browser,url);enable(p,400 if mode=='key_missing' else 200)
   if mode=='head_epoch':resp(p,'saved_current',lambda:click(p,'saved-current'),400)
   p.close();stop(proc);proc=None;trace.append(mode+'-held')
  assert hashlib.sha256(dbpath.read_bytes()).hexdigest()==original_db and count()==['geometry-worker']*5 and not errors and not external and list(project.iterdir())==[project/'keep.txt'] and (project/'keep.txt').read_bytes()==b'preserved'
  (out/'native-proof076.json').write_text(json.dumps({'status':'PASS_ACTUAL_WINDOWS_CHROMIUM_DPAPI_SAVED_SPATIAL','browser':edge.name,'actual_dpapi':True,'actual_user_actions':trace,'worker_count':len(count()),'external_requests':len(external),'page_errors':len(errors),'downloads':downloads,'mesh':[ma,mb,mc],'child_cleanup':stops,'project_unchanged':True,'no_weights':True},indent=2,sort_keys=True));print('PASS actual Windows Chromium protected saved geometry revision/undo/restart/tamper, exact GLB and scoped child cleanup',flush=True)
 except BaseException:
  # Never emit URL/token or full DOM, local vault ciphertext/key, or raw GLB.
  try:(out/'first-failure076.json').write_text(json.dumps({'phase':trace,'worker_count':len(count()),'visible':{k:by(p,k).is_visible() for k in ('panel','controls','saved','saved-preview','saved-summary')} if p else {},'children':stops},sort_keys=True))
  except Exception:pass
  raise
 finally:
  browser.close()
  for proc in list(children):stop(proc)
  assert not children
  (root/'native-reaped.json').write_text(json.dumps({'browser_closed':True,'children':stops,'all_reaped':True},sort_keys=True))
