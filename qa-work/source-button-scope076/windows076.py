"""Actual Windows Chromium UI + authenticated State, exact loopback synthetic sources."""
import argparse,contextlib,http.server,http.client,subprocess,threading,queue,tempfile,os,sys,json,sqlite3,urllib.parse,ipaddress
from pathlib import Path
import fixture076 as F
def child(a):
 import gui,public_web
 from agent import Workspace,Memory
 class Pinned(http.client.HTTPConnection):
  def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
  def request(self,m,p,body=None,headers=None,*,encode_chunked=False):
   assert m=='GET' and body is None and not encode_chunked and "https://"+self.public+p in F.URLS
   return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
 def local(addr):
  if isinstance(addr,tuple):addr=addr[0]
  if addr in (None,'','localhost','127.0.0.1','::1'):return True
  try:return ipaddress.ip_address(addr).is_loopback
  except (ValueError,TypeError):return False
 def audit(event,values):
  addr=values[1] if event=='socket.connect' else values[0] if event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') else None
  if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') and not local(addr):raise PermissionError('synthetic QA network ceiling')
 sys.addaudithook(audit)
 a.trace.write_text('');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),F.Handler);sv.trace=a.trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start()
 public_web.PinnedHTTPS=lambda h,ip,timeout:Pinned(h,sv.server_port);public_web.pinned_ip=lambda h:'93.184.216.34';gui.public_status=lambda:True
 try:gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),gui.PhotoOnlyModel(),False),True)
 finally:sv.shutdown();sv.server_close();t.join()
def api(url,route,data):
 u=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(u.hostname,u.port,timeout=30)
 try:
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();return r.status,r.read()
 finally:c.close()
def latest(db):
 with contextlib.closing(sqlite3.connect(db)) as c:
  rows=c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
  if len(rows)<2:return rows,None
  a=c.execute('SELECT detail FROM chat_anchors WHERE message_id=?',(rows[-1][0],)).fetchone();return rows,json.loads(a[0]) if a else None
def check(a):
 assert os.name=='nt'
 from playwright.sync_api import sync_playwright,expect
 with tempfile.TemporaryDirectory(prefix='source-button-scope076-') as td:
  d=Path(td).resolve();project=d/'project';project.mkdir();db=d/'memory.sqlite';trace=d/'trace.txt';home=d/'home';home.mkdir()
  env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
  p=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'--child','--project',str(project),'--db',str(db),'--trace',str(trace)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace')
  q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
  pw=browser=None;external=[];errors=[];sends=[];browser_ops=[]
  try:
   url=q.get(timeout=30).strip().split()[-1];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
   pw=sync_playwright().start();browser_path=os.environ.get("BOB_REVIEWED_SYSTEM_BROWSER076");assert browser_path and Path(browser_path).is_file()
   browser=pw.chromium.launch(headless=True,executable_path=browser_path,args=['--disable-background-networking','--no-first-run'])
   ctx=browser.new_context(viewport={'width':480,'height':920},service_workers='block')
   def route(r):
    split=urllib.parse.urlsplit(r.request.url)
    if split.scheme in ('http','https') and (split.hostname!='127.0.0.1' or split.port!=u.port):
     external.append(r.request.url);r.abort();return
    r.continue_()
   ctx.route('**/*',route);page=ctx.new_page();expect.set_options(timeout=60000)
   def watch(req):
    path=urllib.parse.urlsplit(req.url).path
    if req.method=='POST' and path in ('/api/chat_stream','/api/chat_send'):sends.append(req.post_data_json)
    if req.method=='POST' and path=='/api/browser066':browser_ops.append(req.post_data_json)
   page.on('request',watch);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda dia:dia.accept())
   with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history',timeout=60000) as initial:page.goto(url,wait_until='domcontentloaded')
   assert initial.value.status==200;expect(page.locator('#chat-send')).to_be_enabled()
   hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(0);scope=page.locator('#turn-ceiling071')
   def seen():return [json.loads(v) for v in trace.read_text().splitlines()]
   def send(text,mode,marker,stored=None):
    before=hist.count();scope.select_option(mode);page.locator('#chat-input').fill(text);page.locator('#chat-send').click()
    expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(marker);expect(page.locator('#chat-send')).to_be_enabled()
    rows,a=latest(db);assert rows[-2][1:]==('user',stored or text) and marker in rows[-1][2]
    assert sends[-1]['network_ceiling071']==mode
    return rows,a
   _,a=send(F.QUERY,'legacy','Dwa wskazane adresy (bez wyszukiwania).');assert a['sources']==F.URLS and seen()==F.URLS
   before,a=send(F.FOLLOW,'local_only','Porównuję zapisane źródła',F.CANONICAL);assert a['sources']==F.URLS and seen()==F.URLS
   for i,r in enumerate(a['read_sources']):assert r['url']==F.URLS[i] and F.TEXT[i] in r['excerpts']
   fresh=hist.last.get_by_role('button',name='Otwórz źródło 1',exact=False);visual=hist.last.get_by_text('Zobacz stronę S1 (nowa karta)',exact=True);saved=hist.last.get_by_role('button',name='Zachowany odczyt S1 w WWW',exact=True)
   scope.select_option('local_only');expect(visual).to_have_attribute('aria-disabled','true');assert visual.get_attribute('href') is None
   count=len(sends);fresh.click();expect(page.locator('#chat-progress')).to_contain_text('Tryb lokalny: nie otwieram nowego publicznego źródła')
   assert len(sends)==count and seen()==F.URLS and latest(db)[0]==before;expect(scope).to_have_value('local_only')
   # No middle click: Windows Chromium may start autoscroll on a non-link.
   # Ordinary physical left click after exact hit-test of the current element.
   native=a.proof_dir.parent/'native-runtime';native.mkdir(exist_ok=True,parents=True)
   stages=native/'source-button-scope076-click-stages.txt'
   def stage(label,**kw):
    with stages.open('a',encoding='utf-8') as out:out.write(json.dumps({'stage':label,**kw},ensure_ascii=False)+'\n')
   stage('fresh_local_blocked',GET=seen(),rows=len(before),POST=len(sends),scope=scope.input_value())
   expect(visual).to_have_count(1);visual.scroll_into_view_if_needed();rect=visual.bounding_box();assert rect
   x,y=rect['x']+rect['width']/2,rect['y']+rect['height']/2
   assert visual.evaluate('(e,p)=>document.elementFromPoint(p.x,p.y)===e',{ 'x':x,'y':y})
   page.mouse.click(x,y,button='left')
   expect(page.locator('#chat-progress')).to_contain_text('Tryb lokalny: nie otwieram nowego publicznego źródła')
   assert len(ctx.pages)==1 and seen()==F.URLS and latest(db)[0]==before and len(sends)==count and not external
   stage('visual_normal_left_local_blocked',GET=seen(),rows=len(before),POST=len(sends),scope=scope.input_value(),tabs=len(ctx.pages))
   expect(saved).to_have_count(1);expect(saved).to_be_enabled();expect(page.locator('#chat-send')).to_be_enabled();expect(scope).to_have_value('local_only')
   browser_before=len(browser_ops);stage('saved_current_ready',message=before[-1][0],number=1,GET=seen(),rows=len(before),browser_POST=browser_before)
   def matches_saved(r):
    req=r.request
    return req.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/browser066' and req.post_data_json.get('op')=='source067'
   try:
    with page.expect_response(matches_saved,timeout=60000) as receipt:saved.click()
    response=receipt.value;op=response.request.post_data_json
    assert response.status==200 and op['network_ceiling071']=='local_only' and op['url']==F.URLS[0] and op['number']==1 and op['message']==before[-1][0]
    assert len(browser_ops)==browser_before+1 and browser_ops[-1]==op
    stage('saved_exact_response',status=response.status,op=op,GET=seen(),rows=len(latest(db)[0]))
    expect(page.locator('#browser066-panel')).to_be_visible();expect(page.locator('#browser066-text')).to_contain_text(F.TEXT[0]);expect(page.locator('#browser066-current')).to_have_text(F.URLS[0]);expect(page.locator('#browser072-ceiling')).to_contain_text('lokalnie');expect(page.locator('#browser072-ceiling')).to_be_enabled()
    assert latest(db)[0]==before and seen()==F.URLS and len(sends)==count and not external
    stage('saved_visible_exact_local',GET=seen(),rows=len(before),browser_POST=len(browser_ops),current=page.locator('#browser066-current').inner_text(),scope=scope.input_value())
   except Exception as exc:
    stage('saved_failure',error=type(exc).__name__,browser_POST=browser_ops[browser_before:],GET=seen(),rows=len(latest(db)[0]),panel_visible=page.locator('#browser066-panel').is_visible(),chat_enabled=page.locator('#chat-send').is_enabled(),scope=scope.input_value())
    raise
   page.locator('#browser066-toggle').click();expect(page.locator('#chat-page')).to_be_visible();expect(scope).to_have_value('local_only')
   scope.select_option('legacy');expect(visual).to_have_attribute('href',F.URLS[0]);fresh.click()
   expect(hist).to_have_count(len(before)+2);expect(hist.last).to_contain_text(F.TEXT[0]);expect(page.locator('#chat-send')).to_be_enabled()
   after,anchor=latest(db);assert after[-2][1:]==('user',F.FRESH) and anchor['url']==F.URLS[0] and F.TEXT[0] in anchor['excerpts']
   assert seen()==F.URLS+[F.URLS[0]] and sends[-1]['network_ceiling071']=='legacy'
   code,raw=api(url,'browser066',op);stale=json.loads(raw);assert code==200 and 'Nie potwierdziłem operacji' in stale['message'] and latest(db)[0]==after and seen()==F.URLS+[F.URLS[0]]
   page.locator('#tools-toggle').click();page.locator('#chat-clear').click();expect(hist).to_have_count(0)
   if not page.locator('#chat-input').is_visible():page.locator('#tools-toggle').click()
   assert latest(db)[0]==[]
   _,held=send(F.FOLLOW,'local_only','Potrzebuję odpowiedzi z potwierdzonymi odczytami')
   assert seen()==F.URLS+[F.URLS[0]] and not external and not errors and len(ctx.pages)==1
   assert not (held or {}).get('read_sources')
   a.proof_dir.mkdir(exist_ok=True,parents=True);native=a.proof_dir.parent/'native-runtime';native.mkdir(exist_ok=True)
   data={'exact_trace':seen(),'local_click_POST':0,'local_GET':0,'saved_local_GET':0,'local_history_unchanged':True,'visual_href_absent_local':True,'visual_href_restored_standard':True,'standard_scope':sends[-2]['network_ceiling071'],'stale_owner_held':True,'reset_held':True,'actual_windows_chromium':True,'browser_version':browser.version,'source_anchor':anchor}
   (native/'source-button-scope076-chromium.txt').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
   print('PASS actual Windows Chromium UI local source click zero GET/history, saved preview local, explicit standard exactly one GET, visual scope and stale/reset held.',flush=True)
   code,_=api(url,'close',{});assert code==200;p.wait(timeout=20);assert p.returncode==0
  finally:
   if browser:browser.close()
   if pw:pw.stop()
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   p.stdout.close();p.stderr.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--project',type=Path);p.add_argument('--db',type=Path);p.add_argument('--trace',type=Path);p.add_argument('--proof-dir',type=Path);a=p.parse_args();child(a) if a.child else check(a)
