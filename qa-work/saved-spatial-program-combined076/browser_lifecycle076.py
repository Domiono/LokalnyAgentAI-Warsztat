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
root=Path(sys.argv[4]).resolve(strict=True);assert root.is_dir() and root.parent.name=='saved-spatial-program-combined076';out=Path('result');out.mkdir(exist_ok=True)
project=root/'project';project.mkdir();(project/'keep.txt').write_bytes(b'preserved');db=root/'chat.sqlite';events=root/'geometry-audit.txt';user=root/'home';user.mkdir();local=root/'localappdata';local.mkdir();appdata=root/'appdata';appdata.mkdir();dl=root/'downloads';dl.mkdir()
children=[];stops=[]
(root/'native-started.json').write_text(json.dumps({'owned':True,'schema':'saved-spatial-program-combined076-native-started'}))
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

def manager(p,already=False):
 if not already:p.locator('#geometry070-panel > summary').click();expect(by(p,'enable')).to_be_enabled()
 if by(p,'storage').get_attribute('open') is None:p.locator('#geometry070-storage > summary').click()
 expect(by(p,'storage-open')).to_be_visible()
def storage_open(p,code=200):return resp(p,'saved_manage_open',lambda:click(p,'storage-open'),code)
def cancel_offer(p,versions,scopes):
 second=[]
 def choose(d):
  if d.message.startswith('Usunąć WSZYSTKIE '):second.append(d.message);d.dismiss()
  else:d.accept()
 p.remove_listener('dialog',confirm_yes);p.on('dialog',choose)
 try:
  x=resp(p,'saved_erase_offer',lambda:click(p,'storage-erase'));assert x['versions']==versions and x['scopes']==scopes and x['all_saved_spatial'] and x['exported_files_untouched'];expect(by(p,'storage-status')).to_contain_text('wszystkie '+str(versions)+' lokalnie zachowane wersje');assert len(second)==1 and str(versions) in second[0];return x
 finally:p.remove_listener('dialog',choose);p.on('dialog',confirm_yes)
def copydb(src,dst):
 a=sqlite3.connect(src);b=sqlite3.connect(dst);a.backup(b);a.close();b.close()

# Mixed owner proof, all positive operations through actual visible product controls.
# Direct API only negative stale replay from an actual reviewed browser request.
import program_backend071 as backend
import goal_contract068 as contract
from contextlib import closing

def pg_call(p,route,selector,code=200):
 with p.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/'+route),timeout=30000) as ready:p.locator(selector).click()
 assert ready.value.status==code,(route,ready.value.status);return ready.value.json(),ready.value.request.post_data_json

def pg_bad(p,url,route,data):
 status=p.evaluate("""async([token,route,data])=>{let r=await fetch('/api/'+route,{method:'POST',headers:{'Content-Type':'application/json','X-Agent-Token':token},body:JSON.stringify(data)});return r.status;}""",[url.split('#')[1],route,data]);assert status==400,(route,status)

def table(db,t):
 with closing(sqlite3.connect(str(db),timeout=10)) as con:return con.execute('SELECT * FROM '+t+' ORDER BY 1').fetchall()

def program_key():
 file=local/'LocalAgentAI/private-agent070/program-pilot.sqlite';assert file.is_file();phase,envelope=table(file,'key_state')[0][1:];assert phase=='enabled' and isinstance(envelope,bytes);plain=Dpapi().unprotect(envelope);prefix=b'BobAI/program-pilot070/protected-key/1\0';assert plain.startswith(prefix) and len(plain)==len(prefix)+32 and prefix not in envelope;del plain;return hashlib.sha256(envelope).hexdigest()

def program_download(p,mid,label,anchor,graph):
 target=dl/(label+'.zip');assert not target.exists()
 with p.expect_download(timeout=30000) as got:p.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True).click()
 got.value.save_as(target);raw=target.read_bytes();assert backend.valid_archive(raw,anchor) and backend.source_goal(raw)==graph;return raw

def program_before_erase(p,url):
 manager(p)
 # Keep a real independently verified program archive before any erase.
 status,_=pg_call(p,'pilot070_program_status','#pg070 > summary');assert status=={'enabled':False,'saved':[]}
 status,_=pg_call(p,'pilot070_program_enable','#pg-enable');assert status=={'enabled':True,'saved':[]};p.locator('#pg-numeric-toggle').click();p.locator('#pg-goal').fill('Lokalny kalkulator kosztu etykiet');p.locator('#pg-title').fill('Koszt etykiet')
 for i,label,maximum in [(1,'Liczba etykiet','600'),(2,'Cena','1000')]:
  p.get_by_label('Nazwa pola '+str(i),exact=True).fill(label);p.get_by_label('Minimum pola '+str(i),exact=True).fill('0');p.get_by_label('Maksimum pola '+str(i),exact=True).fill(maximum);p.get_by_label('Całkowite pole '+str(i),exact=True).check()
 p.locator('#pg-op').click();p.get_by_label('Nazwa działania 1',exact=True).fill('Koszt');p.get_by_label('Pierwsze pole działania 1',exact=True).select_option('p1');p.get_by_label('Operator działania 1',exact=True).select_option('*');p.get_by_label('Drugie pole działania 1',exact=True).select_option('p2')
 graph={'platform':'offline_browser','network':'none','title':'Koszt etykiet','nodes':[{'id':'p1','op':'number','label':'Liczba etykiet','min':'0','max':'600','integer':True},{'id':'p2','op':'number','label':'Cena','min':'0','max':'1000','integer':True},{'id':'r1','op':'formula','expression':'p1*p2'}],'outputs':[{'ref':'r1','label':'Koszt'}]}
 p1,_=pg_call(p,'pilot070_program_manual','#pg-manual');assert p1['status']=='advisory_only' and p1['graph_sha']==contract.digest(graph);assert table(db,'chat_media')==[]
 p.locator('#turn-ceiling071').select_option('local_only');p.locator('#pg-revise').click();p.locator('#pg-revision-text').fill('Zwiększ limit liczby etykiet do 840.');v,_=pg_call(p,'pilot076_revision_begin','#pg-revision-begin');assert v['status']=='choose_fields';field=p.get_by_label('Pole liczbowe 1 · Liczba etykiet · Maksimum',exact=True);expect(field).to_have_value('600');field.fill('840');r,_=pg_call(p,'pilot076_revision_review','#pg-revision-review');assert r['status']=='review';expect(p.locator('#pg-revision-preview')).to_contain_text('600 → 840');p2,_=pg_call(p,'pilot076_revision_commit','#pg-revision-commit');graph['nodes'][0]['max']='840';assert p2['status']=='advisory_only' and p2['graph_sha']==contract.digest(graph) and not p2['source_created'] and table(db,'chat_media')==[]
 prepared,_=pg_call(p,'pilot070_program_select','#pg-select');assert prepared['status']=='awaiting_approval' and not prepared['saved'] and not table(db,'chat_media');kept,_=pg_call(p,'pilot070_program_keep','#pg-keep');assert kept['status']=='source_ready' and kept['executed'] is False;mid=kept['id'];expect(p.get_by_role('button',name='Pobierz źródła ZIP · '+str(mid),exact=True)).to_be_visible();raw=program_download(p,mid,'program-before',kept['anchor'],graph);key=program_key();assert len(table(db,'chat_media'))==1
 # New explicit pending advisory; scope distinct from old retained geometry scopes.
 p.locator('#pg-goal').fill('Drugi lokalny kalkulator etykiet');p3,_=pg_call(p,'pilot070_program_manual','#pg-manual');assert p3['status']=='advisory_only';original=copy.deepcopy(graph);original['nodes'][0]['max']='600';assert p3['graph_sha']==contract.digest(original)
 history=table(db,'chat_messages');media=table(db,'chat_media');p.locator('#pg-revise').click();p.locator('#pg-revision-text').fill('Zwiększ teraz limit do 900.');beg,req=pg_call(p,'pilot076_revision_begin','#pg-revision-begin');assert beg['status']=='choose_fields';f=p.get_by_label('Pole liczbowe 1 · Liczba etykiet · Maksimum',exact=True);expect(f).to_have_value('600');f.fill('900');review,req2=pg_call(p,'pilot076_revision_review','#pg-revision-review');assert review['status']=='review';stale={**req2,'review_sha':review['review_sha'],'confirmation':True}
 # Same-history successful manager open invalidates only the program correction challenge.
 storage_open(p);pg_bad(p,url,'pilot076_revision_commit',stale);assert table(db,'chat_messages')==history and table(db,'chat_media')==media
 # Create new real pending program correction by visible begin, then visible erase offer/cancel.
 v,_=pg_call(p,'pilot076_revision_begin','#pg-revision-begin');assert v['status']=='choose_fields';p.get_by_label('Pole liczbowe 1 · Liczba etykiet · Maksimum',exact=True).fill('910');review,req2=pg_call(p,'pilot076_revision_review','#pg-revision-review');stale2={**req2,'review_sha':review['review_sha'],'confirmation':True};offer=cancel_offer(p,4,2);pg_bad(p,url,'pilot076_revision_commit',stale2);v,_=pg_call(p,'pilot076_revision_begin','#pg-revision-begin');assert v['status']=='clarify' and v['candidates']==['program','saved_geometry_erase'];expect(p.locator('#pg-revision-commit')).to_be_hidden();assert table(db,'chat_messages')==history and table(db,'chat_media')==media
 # Close manager retains exact rows and clears its own challenge; stale erase held.
 resp(p,'saved_disable',lambda:click(p,'storage-close'));reject(p,url,'saved_erase_confirm',{'token':offer['token'],'confirmation':True});assert table(db,'chat_messages')==history and table(db,'chat_media')==media and program_key()==key
 return {'raw':raw,'mid':mid,'anchor':kept['anchor'],'graph':graph,'key':key,'history':history,'media':media,'sha':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'trace':['program-reviewed-and-kept-source','manager-open-stale-program-commit-held','erase-offer-peer-clarified','manager-close-retained-program-and-stale-erase-held']}

def program_after_erase(p,url,prior):
 assert table(db,'chat_messages')==prior['history'] and table(db,'chat_media')==prior['media'] and program_key()==prior['key'];v,_=pg_call(p,'pilot076_revision_begin','#pg-revision-begin');assert v['status']=='choose_fields';f=p.get_by_label('Pole liczbowe 1 · Liczba etykiet · Maksimum',exact=True);expect(f).to_have_value('600');f.fill('920');r,_=pg_call(p,'pilot076_revision_review','#pg-revision-review');assert r['status']=='review';cancel,_=pg_call(p,'pilot076_revision_cancel','#pg-revision-cancel');assert cancel['status']=='cancelled';expect(p.locator('#pg-select')).to_be_visible();assert table(db,'chat_messages')==prior['history'] and table(db,'chat_media')==prior['media']
 raw=program_download(p,prior['mid'],'program-after',prior['anchor'],prior['graph']);assert raw==prior['raw']==(dl/'program-before.zip').read_bytes() and program_key()==prior['key']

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
  # Fresh launch guarantees geometry and saved storage default off. Independent manager opens prior retained store.
  proc,url=start();p=page(browser,url);manager(p);storage_open(p);off=cancel_offer(p,3,1);reject(p,url,'saved_erase_confirm',{'token':'f'*64,'confirmation':True});reject(p,url,'saved_erase_confirm',{'token':off['token'],'confirmation':1});trace.append('cancel-count3-scope1');assert len(count())==5
  # Normal visible new chat turn changes exact scope; old offer must be stale.
  second_goal='zrób model 3d nowego testowego podestu z trzema wymiarami';send_goal(p,second_goal);reject(p,url,'saved_erase_confirm',{'token':off['token'],'confirmation':True});resp(p,'saved_disable',lambda:click(p,'storage-close'));expect(by(p,'storage-status')).to_contain_text('Zachowane wersje pozostały');trace.append('stale-offer-and-close-retain')
  p.locator('#geometry070-panel > summary').click();enable(p,goal_text=second_goal)
  for i,q in enumerate(spec['parts']):click(p,'spatial-add');fill(by(p,'spatial-parts').locator(':scope > fieldset').nth(i),q)
  for i,q in enumerate(spec['contacts']):click(p,'spatial-contact');row=by(p,'spatial-contacts').locator(':scope > fieldset').nth(i);row.get_by_label('Dolna część').select_option(q[0]);row.get_by_label('Górna część').select_option(q[1]);
  d=resp(p,'spatial_prepare',lambda:click(p,'spatial-prepare'));assert not d['saved'] and len(count())==5;r=resp(p,'select',lambda:click(p,'select'));assert r['sha']==x['sha'] and len(count())==7;new=resp(p,'saved_adopt',lambda:click(p,'saved-adopt'));assert new['sha']==x['sha'] and new['version']!=x['version'];assert export(p,new,'second-scope-original')==a;resp(p,'disable',lambda:click(p,'disable'));expect(by(p,'controls')).to_be_hidden();manager(p,already=True);storage_open(p);off2=cancel_offer(p,4,2);trace.append('second-scope-count4-close-retained');p.close();stop(proc);proc=None
  # Preserve original synthetic store and an unrelated sentinel. Verify count and no raw chat text retained.
  sentinel=dbpath.parent/'other-store-synthetic.txt';sentinel.write_bytes(b'other store unchanged');original_db=hashlib.sha256(dbpath.read_bytes()).hexdigest();q=sqlite3.connect(dbpath);assert q.execute('SELECT count(*) FROM versions').fetchone()[0]==4 and q.execute('SELECT count(*) FROM heads').fetchone()[0]==2 and all(goal.encode() not in r[0] and second_goal.encode() not in r[0] for r in q.execute('SELECT record FROM versions'));q.close()
  for mode in ('head_epoch','key_missing'):
   loc=root/('tamper-'+mode);dst=loc/'LocalAgentAI/private-agent070';dst.mkdir(parents=True);copydb(dbpath,dst/dbpath.name);q=sqlite3.connect(dst/dbpath.name);q.execute('UPDATE heads SET epoch=epoch+1' if mode=='head_epoch' else 'DELETE FROM key_state');q.commit();q.close();proc,url=start(localapp=loc);p=page(browser,url);manager(p);storage_open(p,400 if mode=='key_missing' else 200)
   if mode=='head_epoch':resp(p,'saved_erase_offer',lambda:click(p,'storage-erase'),400)
   p.close();stop(proc);proc=None;q=sqlite3.connect(dst/dbpath.name);assert q.execute('SELECT count(*) FROM versions').fetchone()[0]==4;q.close();trace.append(mode+'-erase-held')
  assert hashlib.sha256(dbpath.read_bytes()).hexdigest()==original_db and count()==['geometry-worker']*7
  # Actual user visible two-confirmation erase from geometry-off storage manager.
  proc,url=start();p=page(browser,url);expect(p.locator('#chat-history .bubble.user').last).to_contain_text(second_goal,timeout=30000);program=program_before_erase(p,url);trace.extend(program['trace']);manager(p,already=True);storage_open(p)
  with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_saved_erase_offer'),timeout=30000) as eo:
   with p.expect_response(lambda r:r.url.endswith('/api/pilot070_geometry_saved_erase_confirm'),timeout=30000) as ec:click(p,'storage-erase')
  assert eo.value.status==ec.value.status==200;offer=eo.value.json();done=ec.value.json();assert offer['versions']==4 and offer['scopes']==2 and done=={'erased_versions':4,'erased_scopes':2,'retained_local':False,'exported_files_untouched':True,'enabled':False};expect(by(p,'storage-status')).to_contain_text('Nie jest to gwarancja bezpiecznego wymazania');reject(p,url,'saved_erase_confirm',{'token':offer['token'],'confirmation':True});program_after_erase(p,url,program);trace.extend(['program-fresh-review-after-erase','program-archive-and-dpapi-preserved']);p.close();stop(proc);proc=None
  q=sqlite3.connect(dbpath);assert q.execute('SELECT count(*) FROM versions').fetchone()[0]==0 and q.execute('SELECT count(*) FROM heads').fetchone()[0]==0 and q.execute('SELECT phase,envelope FROM key_state').fetchone()==('disabled',None);q.close();assert sentinel.read_bytes()==b'other store unchanged' and all(hashlib.sha256((dl/(r['label']+'.glb')).read_bytes()).hexdigest()==r['sha256'] for r in downloads);assert count()==['geometry-worker']*7 and not errors and not external and list(project.iterdir())==[project/'keep.txt'] and (project/'keep.txt').read_bytes()==b'preserved';trace.append('explicit-logical-erase4-two-scopes-exports-preserved')
  (out/'native-proof076.json').write_text(json.dumps({'status':'PASS_ACTUAL_WINDOWS_DPAPI_MIXED_SAVED_SPATIAL_PROGRAM','browser':edge.name,'actual_dpapi':True,'actual_user_actions':trace,'worker_count':len(count()),'external_requests':len(external),'page_errors':len(errors),'downloads':downloads,'mesh':[ma,mb,mc],'child_cleanup':stops,'project_unchanged':True,'no_weights':True,'logical_erased_versions':4,'logical_erased_scopes':2,'key_envelope_absent':True,'other_store_unchanged':True,'exports_unchanged':True,'no_physical_wipe_claim':True,'program_archive_unchanged':True,'program_dpapi_key_unchanged':True,'program_stale_commit_held':True,'program_erase_peer_clarified':True,'program_after_erase_new_review':True,'program_no_execution':True,'program_archive_sha256':program['sha'],'program_archive_bytes':program['bytes']},indent=2,sort_keys=True));print('PASS actual Windows Chromium protected saved geometry lifecycle, logical erase4/two scopes, unchanged exports and child cleanup',flush=True)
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
