"""Actual disposable Bob UI, exact loopback only, no model or project execution."""
import argparse,contextlib,hashlib,http.client,json,os,pathlib,queue,sqlite3,subprocess,sys,tempfile,threading,urllib.parse
D=pathlib.Path(__file__).resolve().parent
P=argparse.ArgumentParser();P.add_argument('--child',choices=('old','new'));P.add_argument('--project',type=pathlib.Path);P.add_argument('--db',type=pathlib.Path);P.add_argument('--audit-file',type=pathlib.Path);P.add_argument('--browser',type=pathlib.Path);P.add_argument('--local-linux-only',action='store_true');a=P.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
if a.child:
 sys.path.insert(0,str(pathlib.Path(os.environ['BOB_DRAFT_'+a.child.upper()]).resolve()/'bob-python'))
 calls=[]
 def audit(event,values):
  if event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.sendto','socket.getnameinfo'):
   h=values[1] if event in ('socket.connect','socket.bind','socket.sendto') else values[0]
   if isinstance(h,tuple):h=h[0]
   if h in ('127.0.0.1','::1','localhost'):return
  elif event not in ('subprocess.Popen','os.system','os.exec','os.spawn'):return
  calls.append(event);raise AssertionError('unapproved effect')
 sys.addaudithook(audit)
 import gui
 from agent import Workspace,Memory
 class NoModel(gui.PhotoOnlyModel):
  def complete(self,*args,**kw):calls.append('model');raise AssertionError('unexpected inference')
 # Startup status is intentionally offline; no public provider injection.
 gui.public_status=lambda:False
 try:gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),NoModel(),False),True)
 finally:a.audit_file.write_text(json.dumps({'attempts':len(calls)}),encoding='utf-8')
 assert not calls
 sys.exit(0)
from playwright.sync_api import sync_playwright,expect
assert a.browser and a.browser.is_file()
if not a.local_linux_only:assert os.name=='nt' and sha(a.browser.read_bytes())=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
else:assert os.name=='posix'
R=pathlib.Path(os.environ['BOB_DRAFT_SCRATCH']).resolve();O=pathlib.Path(os.environ['BOB_DRAFT_PROOF']).resolve()/'native-runtime';assert R.is_dir() and O.is_dir()
def state(db):
 if not db.exists():return [],None
 with contextlib.closing(sqlite3.connect(db)) as c:
  return c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall(),c.execute('SELECT anchor,content FROM chat_patch_draft').fetchone()
def api(url,route,data):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();return r.status,json.loads(r.read())
 finally:c.close()
rows=[];closed=0;external=[];errors=[];phase='startup';process=None;context=None;page=None;url=None
def diagnostic(cls,exc,tb):
 print('HOLD exact-draft browser phase='+phase+' exception='+ (cls.__name__ if cls.__name__ in ('AssertionError','TimeoutError','TargetClosedError','CalledProcessError','Empty','OSError','ValueError','KeyError','RuntimeError') else 'UNKNOWN'),file=sys.stderr)
sys.excepthook=diagnostic
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,executable_path=str(a.browser),args=['--disable-background-networking','--disable-sync','--no-first-run']+(['--no-sandbox'] if a.local_linux_only else []));expect.set_options(timeout=30000)
 try:
  for c in json.loads((D/'original-positive-locked.json').read_text(encoding='utf-8')):
   phase=c['id']+'-prepare';d=R/c['id'];d.mkdir();project=d/'project';project.mkdir();f=project/c['path'];before=c['source'].encode();expected=c['expected'].encode();f.write_bytes(before);db=d/'memory.sqlite';home=d/'home';home.mkdir();approvals=[]
   env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
   def start(arm):
    global process,context,page,url
    old=state(db)[0];auditfile=d/('audit-'+str(len(list(d.glob('audit-*'))))+'.json')
    process=subprocess.Popen([sys.executable,'-u',str(D/'browser079.py'),'--child',arm,'--project',str(project),'--db',str(db),'--audit-file',str(auditfile)],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8');process.auditfile=auditfile
    q=queue.Queue();threading.Thread(target=lambda:q.put(process.stdout.readline()),daemon=True).start();line=q.get(timeout=40).strip();prefix='Otwórz ten prywatny lokalny adres: ';assert line.startswith(prefix);url=line[len(prefix):];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
    context=browser.new_context(viewport={'width':480,'height':920},service_workers='block')
    def route(r):
     target=urllib.parse.urlsplit(r.request.url)
     if target.scheme in ('http','https') and (target.hostname!='127.0.0.1' or target.port!=u.port):external.append(True);r.abort()
     else:r.continue_()
    context.route('**/*',route);page=context.new_page();page.on('pageerror',lambda _:errors.append(True))
    def confirm(di):
     if di.type=='confirm' and di.message=='Zapisać zmianę w '+c['path']+'?':approvals.append(di.message);di.accept()
     else:errors.append(True);di.dismiss()
    page.on('dialog',confirm)
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history') as rr:page.goto(url,wait_until='domcontentloaded')
    assert rr.value.status==200;expect(page.locator('#chat-history .bubble')).to_have_count(len(old));expect(page.locator('#chat-send')).to_be_enabled();code,info=api(url,'info',{});assert code==200;expect(page.locator('#chat-local .proposal')).to_have_count(len(info['proposals']));assert state(db)[0]==old
   def stop():
    global process,context,page,url,closed
    context.close();context=None;page=None;assert api(url,'close',{})[0]==200;process.wait(timeout=20);assert process.returncode==0;assert json.loads(process.auditfile.read_text())=={'attempts':0};process.stdout.close();process.stderr.close();closed+=1;process=None;url=None
   def send(text,marker=None):
    old=state(db)[0];hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(len(old));page.locator('#turn-ceiling071').select_option('local_only');page.locator('#chat-input').fill(text)
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_stream') as rr:page.locator('#chat-send').click()
    assert rr.value.status==200 and rr.value.request.post_data_json['text']==text and rr.value.request.post_data_json['network_ceiling071']=='local_only';expect(hist).to_have_count(len(old)+2);expect(page.locator('#chat-send')).to_be_enabled();cur=state(db)[0];assert cur[:-2]==old and cur[-2][1:]==('user',text) and cur[-1][1]=='assistant';assert marker is None or marker in cur[-1][2];expect(hist.last).to_contain_text(marker or cur[-1][2]);assert f.read_bytes()==before;return cur[-1][2]
   start('new');send(c['goal'],'Przygotowałem');expect(page.locator('#chat-local .proposal')).to_have_count(1);wire,content=state(db)[1];wire=json.loads(wire);key=wire['proposal'];assert wire['kind']=='exact_patch_draft079' and wire['exact_old079']==sha(before) and content.encode()==expected;send(c['follow'],'Poprawka czeka');send('Oblicz 7 razy 6','42');stop()
   phase=c['id']+'-old-hold';start('old');expect(page.locator('#chat-local .proposal')).to_have_count(0);assert api(url,'apply',{'id':key})[0]==400;send('Wznów poprawkę','Nie ma zapisanej poprawki');assert json.loads(state(db)[1][0])==wire and api(url,'apply',{'id':key})[0]==400;stop()
   phase=c['id']+'-resume';start('new');send('Wznów poprawkę','Poprawka czeka');expect(page.locator('#chat-local .proposal')).to_have_count(1);assert json.loads(state(db)[1][0])==wire and state(db)[1][1].encode()==expected
   if c['mode']=='revise':
    oldkey=key;send(c['correction'],'Przygotowałem nową wersję poprawki');wire=json.loads(state(db)[1][0]);key=wire['proposal'];expected=c['revised'].encode();assert key!=oldkey and wire['exact_old079']==sha(before) and state(db)[1][1].encode()==expected;assert api(url,'apply',{'id':oldkey})[0]==400;stop();start('new');expect(page.locator('#chat-local .proposal')).to_have_count(1)
   phase=c['id']+'-explicit';card=page.locator('#chat-local .proposal');expect(card).to_have_count(1)
   if c['mode']=='cancel':
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/discard') as rr:card.get_by_role('button',name='Odrzuć',exact=True).click()
    assert rr.value.status==200 and rr.value.request.post_data_json=={'id':key};assert f.read_bytes()==before and not approvals
   else:
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/apply') as rr:card.get_by_role('button',name='Zapisz poprawkę',exact=True).click()
    assert rr.value.status==200 and rr.value.request.post_data_json=={'id':key};assert len(approvals)==1 and f.read_bytes()==expected
   expect(card).to_have_count(0);assert state(db)[1] is None;assert api(url,'apply',{'id':key})[0]==400;stop();assert not external and not errors
   rows.append({'id':c['id'],'wire':wire['kind'],'downgrade_held':True,'natural_resume':True,'mode':c['mode'],'explicit_click':True,'before_sha256':sha(before),'after_sha256':sha(f.read_bytes()),'source_unchanged_until_explicit':True});(O/'browser-partial.txt').write_text(json.dumps(rows,sort_keys=True),encoding='utf-8')
  assert len(rows)==6 and closed==19;browser.close();(O/'browser-summary.txt').write_text(json.dumps({'actual_windows_edge':not a.local_linux_only,'actual_linux_chromium':a.local_linux_only,'rows':rows,'owned_children_reaped':closed,'external_page_requests':len(external),'page_errors':len(errors),'model_external_process_attempts':0,'explicit_approvals':5,'explicit_cancel':1},sort_keys=True),encoding='utf-8');print('PASS exact versioned draft native UI six goals, five explicit approvals, one cancel, 19 children reaped')
 finally:
  if context is not None:context.close()
  if process is not None:
   if process.poll() is None:process.terminate();process.wait(timeout=15)
   process.stdout.close();process.stderr.close()
  browser.close()
