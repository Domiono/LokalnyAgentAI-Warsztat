"""Actual Windows Edge/UI or explicit authenticated host-only smoke; locked loopback, no provider/model."""
import argparse,contextlib,http.server,http.client,subprocess,threading,queue,tempfile,os,sys,json,sqlite3,urllib.parse,ipaddress,hashlib,time,traceback
from pathlib import Path
import fixture079 as F
def loopback(a):
 if isinstance(a,tuple):a=a[0]
 if a in (None,'','localhost','127.0.0.1','::1'):return True
 try:return ipaddress.ip_address(a).is_loopback
 except (ValueError,TypeError):return False
def audit(event,values):
 if event in ('socket.connect','socket.bind','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo'):
  a=values[1] if event in ('socket.connect','socket.bind') else values[0]
  if not loopback(a):raise PermissionError('synthetic QA network ceiling')
sys.addaudithook(audit)
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port,timeout):super().__init__('127.0.0.1',port,timeout=timeout);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):
  assert m=='GET' and body is None and not encode_chunked
  assert [self.public,p] in F.EXPECTED,'unapproved synthetic request'
  return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
class NoModel:
 text_available=False
 def complete(self,*a,**kw):raise AssertionError('unexpected model inference')
def child(a):
 import gui,web_search,public_web
 from agent import Workspace,Memory
 web_search.PinnedHTTPS=public_web.PinnedHTTPS=lambda h,ip,timeout:Pinned(h,a.port,timeout)
 web_search.pinned_ip=public_web.pinned_ip=lambda h:'93.184.216.34';gui.public_status=lambda:True
 gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),NoModel(),False),True)
def api(url,route,data):
 u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
 c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();return r.status,r.read()
 finally:c.close()
def snapshot(db):
 if not db.exists():return [],[]
 with contextlib.closing(sqlite3.connect(db)) as c:
  rows=c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
  anchors=c.execute('SELECT message_id,detail FROM chat_anchors ORDER BY message_id').fetchall()
 return rows,anchors
def latest(db):
 rows,anchors=snapshot(db);a=dict(anchors).get(rows[-1][0]) if rows else None
 return rows,json.loads(a) if a is not None else None
def digest(b):return hashlib.sha256(b).hexdigest()
def write_bounded(out,name,data):
 raw=json.dumps(data,ensure_ascii=False,separators=(',',':'),sort_keys=True).encode()
 assert len(raw)<=32768
 (out/name).write_bytes(raw)
def check(a):
 assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
 if not a.http_only:
  assert os.name=='nt' and a.browser is not None and a.browser.is_file()
  assert digest(a.browser.read_bytes())=='16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43'
 assert a.proof_dir.is_dir()
 out=a.proof_dir/'native-runtime';out.mkdir(exist_ok=True)
 phase='startup';closed=[];external=[];page_errors=[];req_count=0;count=0;pw=browser=context=page=None;p=None;url=None
 with tempfile.TemporaryDirectory(prefix='grounded079-') as td:
  d=Path(td).resolve();project=d/'project';project.mkdir();db=d/'memory.sqlite';trace=d/'trace.txt';trace.write_text('',encoding='utf-8');home=d/'home';home.mkdir()
  # Parent browser environment stays normal; only owned backend children use
  # disposable home/account paths. No prior private profile or browser login.
  env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
  sv=http.server.HTTPServer(('127.0.0.1',0),F.Handler);sv.trace=trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start()
  def observed():return [json.loads(x) for x in trace.read_text(encoding='utf-8').splitlines()]
  def seen(n):assert observed()==F.EXPECTED[:n]
  def start():
   nonlocal p,url,context,page
   before=snapshot(db)
   assert p is None and context is None and page is None
   p=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'--child','--project',str(project),'--db',str(db),'--port',str(sv.server_port)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='strict')
   line=queue.Queue();threading.Thread(target=lambda:line.put(p.stdout.readline()),daemon=True).start()
   startup=line.get(timeout=40).strip();prefix='Otwórz ten prywatny lokalny adres: '
   assert startup.startswith(prefix);url=startup[len(prefix):];u=urllib.parse.urlsplit(url)
   assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
   assert snapshot(db)==before
   if browser is not None:
    context=browser.new_context(viewport={'width':480,'height':920},service_workers='block')
    def route(request):
     target=urllib.parse.urlsplit(request.request.url)
     if target.scheme in ('http','https') and (target.hostname!='127.0.0.1' or target.port!=u.port):
      external.append(True);request.abort();return
     request.continue_()
    context.route('**/*',route);page=context.new_page()
    page.on('pageerror',lambda _:page_errors.append(True))
    def confirm(dia):
     if dia.type=='confirm' and dia.message=='Wyczyścić lokalną historię rozmowy?':dia.accept()
     else:page_errors.append(True);dia.dismiss()
    page.on('dialog',confirm)
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history',timeout=60000) as initial:
     page.goto(url,wait_until='domcontentloaded')
    assert initial.value.status==200
    expect(page.locator('#chat-send')).to_be_enabled()
    expect(page.locator('#chat-history .bubble')).to_have_count(len(before[0]))
   code,raw=api(url,'chat_history',{});assert code==200
   assert [(r['role'],r['content']) for r in json.loads(raw)['history']]==[(r[1],r[2]) for r in before[0]]
   assert snapshot(db)==before
  def close():
   nonlocal p,url,context,page
   assert p is not None and p.poll() is None
   if context is not None:context.close();context=None;page=None
   code,_=api(url,'close',{});assert code==200
   p.wait(timeout=20);assert p.returncode==0
   closed.append(p.pid);p.stdout.close();p.stderr.close();p=None;url=None
  def send(q,marker,scope='local_only'):
   nonlocal req_count
   old=snapshot(db)[0];before_count=len(old)
   if page is not None:
    hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(before_count)
    control=page.locator('#turn-ceiling071');control.select_option(scope);expect(control).to_have_value(scope)
    editor=page.locator('#chat-input');editor.fill(q);expect(editor).to_have_value(q)
    with page.expect_request(lambda r:r.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_stream',timeout=60000) as event:
     with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_stream',timeout=60000) as response:
      page.locator('#chat-send').click()
    actual=event.value.post_data_json;assert actual['text']==q and actual['network_ceiling071']==scope and response.value.status==200
    expect(hist).to_have_count(before_count+2);expect(hist.last).to_contain_text(marker);expect(page.locator('#chat-send')).to_be_enabled()
   else:
    code,raw=api(url,'chat_stream',{'text':q,'network_ceiling071':scope});assert code==200
    replies=[x['result'] for x in map(json.loads,raw.splitlines()) if 'result' in x];assert len(replies)==1 and marker in replies[0]['answer']
   req_count+=1
   rows,a=latest(db);assert len(rows)==before_count+2 and rows[:-2]==old and rows[-2][1:]==('user',q) and rows[-1][1]=='assistant' and marker in rows[-1][2]
   code,raw=api(url,'chat_history',{});assert code==200;row=json.loads(raw)['history'][-1];assert row['content']==rows[-1][2]
   sources=row.get('sources',[])
   if page is not None:
    body=rows[-1][2]
    if sources:body=body.split('Źródła odczytane przez Boba:',1)[0].strip()
    msg=hist.last.locator(':scope > div').first
    assert ' '.join(body.split())==' '.join(msg.inner_text().split())
    links=hist.last.locator('a[title][href^="https://"]');expect(links).to_have_count(len(sources))
    assert [links.nth(i).get_attribute('href') for i in range(len(sources))]==sources
   return {'answer':rows[-1][2],'anchor':a or {},'rendered_source_targets':sources}
  def known(r,urls,body):
   a=r['anchor'];assert a['sources']==urls and r['rendered_source_targets']==urls and len(a['read_sources'])==len(urls)
   for i,x in enumerate(body):assert a['read_sources'][i]['url']==urls[i] and x in a['read_sources'][i]['excerpts'] and x in r['answer']
   assert 'UNVERIFIED 9999' not in json.dumps(r,ensure_ascii=False) and 'HIDDEN-DECOY-077' not in json.dumps(r,ensure_ascii=False)
  try:
   if not a.http_only:
    from playwright.sync_api import sync_playwright,expect
    pw=sync_playwright().start();browser=pw.chromium.launch(headless=True,executable_path=str(a.browser))
    expect.set_options(timeout=60000)
   phase='startup';start();seen(0);assert snapshot(db)==([],[])
   results=[];n=0
   for c in F.C:
    phase=c['id']+'-read'
    for i,doc in enumerate(c['pages']):
     target='https://'+c['host']+doc['path'];r=send('Otworz '+target,'Odczytałem publiczną stronę:',scope='legacy');n+=1;seen(n)
     assert r['anchor']['url']==target and r['anchor']['page_body_indexes069']
    phase=c['id']+'-local-grounded';answer=send(F.Q,F.marker(c));F.verify(c,answer['answer'],answer['rendered_source_targets']);seen(n)
    phase=c['id']+'-restart';close();start();seen(n)
    repeated=send(F.Q,F.marker(c));F.verify(c,repeated['answer'],repeated['rendered_source_targets']);seen(n)
    assert repeated['answer']==answer['answer']
    results.append({'id':c['id'],'answer':answer,'restart':repeated})
   phase='clear'
   if page is not None:
    page.locator('#tools-toggle').click();page.locator('#chat-clear').click();expect(page.locator('#chat-history .bubble')).to_have_count(0)
    if not page.locator('#chat-input').is_visible():page.locator('#tools-toggle').click()
   else:
    code,_=api(url,'chat_clear',{});assert code==200
   assert snapshot(db)==([],[]);cleared=send(F.Q,'Nie ma odpowiednich zapisanych fragmentów');assert not cleared['rendered_source_targets'];seen(12)
   count=12;close()
   assert req_count==21 and len(closed)==5 and len(set(closed))==5 and observed()==F.EXPECTED and not external and not page_errors
   write_bounded(out,'grounded079-receipt.txt',{'cases':results,'cleared':cleared,'exact_trace':observed(),'local_only_extra_GET':0})
   browser_version=browser.version if browser else None
   if browser is not None:
    browser.close();assert not browser.is_connected();browser=None;pw.stop();pw=None
   write_bounded(out,'grounded079-summary.txt',{'actual_windows_chromium':not a.http_only,'browser_version':browser_version,'cases':4,'exact_chat_inputs':req_count,'exact_trace':observed(),'local_only_extra_GET':0,'owned_child_processes_reaped':len(closed),'history_reset_and_restart':True,'external_page_requests':len(external),'page_errors':len(page_errors),'browser_closed':True})
   print('PASS actual '+('authenticated host HTTP' if a.http_only else 'Windows Chromium UI')+' grounded body arithmetic, exact 109/139 and metadata137 held, restart/clear, 12 GET local zero.')
  except BaseException as e:
   frames=[{'file':Path(f.filename).name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__) if Path(f.filename).name=='windows079.py']
   # No message, actual browser DOM, token, endpoint or private paths.
   write_bounded(out,'grounded079-first-failure.txt',{'phase':phase,'exception':type(e).__name__,'known_fixture_frames':frames[-8:],'inputs':req_count,'trace_count':len(observed()),'exact_locked_prefix':observed()==F.EXPECTED[:len(observed())],'normal_child_wait_count':len(closed)})
   raise SystemExit(1) from None
  finally:
   if context is not None:context.close()
   if browser is not None:browser.close()
   if pw is not None:pw.stop()
   if p is not None:
    if p.poll() is None:p.terminate();p.wait(timeout=10)
    p.stdout.close();p.stderr.close()
   sv.shutdown();sv.server_close();t.join()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--http-only',action='store_true');p.add_argument('--project',type=Path);p.add_argument('--db',type=Path);p.add_argument('--port',type=int);p.add_argument('--proof-dir',type=Path);p.add_argument('--browser',type=Path);a=p.parse_args();child(a) if a.child else check(a)
