"""Actual localhost lower transport + authenticated UI; Windows Chromium or host HTTP preflight."""
import argparse,contextlib,http.server,http.client,subprocess,threading,queue,tempfile,os,sys,json,sqlite3,urllib.parse,ipaddress,hashlib
from pathlib import Path
import fixture074 as F
import verify075 as V
class Pinned(http.client.HTTPConnection):
 def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
def child(a):
 import gui,web_search,public_web
 from agent import Workspace,Memory
 def local(addr):
  if isinstance(addr,tuple):addr=addr[0]
  if addr in (None,'','localhost','127.0.0.1','::1'):return True
  try:return ipaddress.ip_address(addr).is_loopback
  except (ValueError,TypeError):return False
 def audit(event,values):
  addr=values[1] if event=='socket.connect' else values[0] if event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') else None
  if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo') and not local(addr):raise PermissionError('synthetic QA network ceiling')
 sys.addaudithook(audit)
 assert a.trace.is_file();sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),F.Handler);sv.trace=a.trace;t=threading.Thread(target=sv.serve_forever,daemon=True);t.start()
 trans=lambda h,ip,timeout:Pinned(h,sv.server_port)
 web_search.PinnedHTTPS=public_web.PinnedHTTPS=trans;web_search.pinned_ip=public_web.pinned_ip=lambda h:'93.184.216.34';gui.public_status=lambda:True
 try:gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),gui.PhotoOnlyModel(),False),True)
 finally:sv.shutdown();sv.server_close();t.join()
def api(url,route,data):
 u=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();return r.status,r.read()
 finally:c.close()
def journal(db):
 if not db.exists():return []
 with contextlib.closing(sqlite3.connect(db)) as c:
  rows=c.execute('SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id').fetchall()
  return [{'id':r[0],'role':r[1],'content':r[2],'context_reset':r[3],**({'anchor':json.loads(r[4])} if r[4] else {})} for r in rows]
def check(a):
 if not a.http_only:assert os.name=='nt'
 with tempfile.TemporaryDirectory(prefix='context-handoff075-') as td:
  d=Path(td).resolve();project=d/'project';project.mkdir();(project/'neutral.txt').write_bytes(b'unchanged synthetic\n');db=d/'memory.sqlite';trace=d/'trace.txt';trace.write_text('');home=d/'home';home.mkdir()
  env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
  p=pw=browser=page=None;url='';external=[];errors=[];requests=[];expected=[];proof=[];last=[];roots={x["id"]:x["text"] for x in F.C["turns"]};project_key=hashlib.sha256(str(project).encode()).hexdigest();archives={}
  def observed():return [json.loads(x) for x in trace.read_text(encoding='utf-8').splitlines()]
  def launch():
   nonlocal p,url,page,hist
   p=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'--child','--project',str(project),'--db',str(db),'--trace',str(trace)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace')
   q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start();url=q.get(timeout=30).strip().split()[-1];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
   if browser:
    page=browser.new_page(viewport={'width':480,'height':920});expect.set_options(timeout=60000)
    def watch(req):
     split=urllib.parse.urlsplit(req.url)
     if split.scheme in ('http','https') and (split.hostname!='127.0.0.1' or split.port!=u.port):external.append(req.url)
     if req.method=='POST' and split.path=='/api/chat_stream':requests.append(req.post_data_json)
    page.on('request',watch);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda dia:dia.accept())
    def ceiling(route):
     target=urllib.parse.urlsplit(route.request.url)
     if target.scheme in ('http','https') and (target.hostname!='127.0.0.1' or target.port!=u.port):route.abort();return
     route.continue_()
    page.route('**/*',ceiling)
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history',timeout=60000) as initial:page.goto(url,wait_until='domcontentloaded')
    assert initial.value.status==200;expect(page.locator('#chat-send')).to_be_enabled();hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(len(last))
  def stop():
   nonlocal p,page
   if page:page.close();page=None
   if p:
    code,_=api(url,'close',{});assert code==200;p.wait(timeout=20);assert p.returncode==0
    p.stdout.close();p.stderr.close();p=None
  hist=None
  try:
   if not a.http_only:
    from playwright.sync_api import sync_playwright,expect
    pw=sync_playwright().start();browser=pw.chromium.launch(headless=True)
   launch();assert journal(db)==[] and observed()==[]
   for row in F.C['turns']:
    if row.get('restart_before'):
     old=journal(db);stop();launch();assert journal(db)==old==last and observed()==expected
    text=row['text'];mark=row['marker'];before=len(last)
    if page:
     expect(hist).to_have_count(before);expect(page.locator('#chat-send')).to_be_enabled();sel=page.locator('#turn-ceiling071');sel.select_option("local_only" if row.get("local") else "legacy");expect(sel).to_have_value("local_only" if row.get("local") else "legacy");page.locator('#chat-input').fill(text)
     n=len(requests)
     with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_stream',timeout=60000) as sent:page.locator('#chat-send').click()
     assert sent.value.status==200;expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(mark);expect(page.locator('#chat-send')).to_be_enabled()
     assert len(requests)==n+1 and requests[-1]['text']==text and requests[-1]['network_ceiling071']==('local_only' if row.get('local') else 'legacy')
    else:
     code,raw=api(url,'chat_stream',{'text':text,'network_ceiling071':'local_only' if row.get('local') else 'legacy'});assert code==200
     replies=[x['result'] for x in map(json.loads,raw.splitlines()) if 'result' in x];assert len(replies)==1 and mark in replies[0]['answer'],(row['id'],replies,observed())
    now=journal(db);assert len(now)==before+2 and now[:before]==last and now[-2]['role']=='user' and now[-2]['content']==text and now[-1]['role']=='assistant' and mark in now[-1]['content'],(row['id'],now[-2:]);last=now
    anchor=now[-1].get('anchor');get=row.get('get')
    if get:
     expected.append(F.expected(get))
     if get=='page':assert anchor['kind']=='web' and anchor['url']==F.C['url'] and F.C['quote'] in now[-1]['content']
     else:assert anchor['kind']=='search' and anchor['query']==F.C[get] and anchor['links'][0]['url']==F.C['url'] and F.C[get] in now[-1]['content']
     if page:
      expect(hist.last).to_contain_text(F.C['quote'] if get=='page' else F.C[get])
    elif row.get('exact'):
     assert anchor and anchor['kind']=='calc065' and [anchor['exact_n067'],anchor['exact_d067']]==row['exact'] and anchor['mode']==row['mode'] and anchor['unit']==row.get('unit',''),(row['id'],anchor)
    elif row.get('receipt'):
     goal=V.receipt(anchor,row,roots,project_key)
     if row['receipt']['depth']>0:assert goal in now[-1]['content']
    elif row.get('artifact'):
     assert anchor and anchor['kind']=='local_blender'
    elif row.get('hold'):assert anchor is None
    with contextlib.closing(sqlite3.connect(db)) as c:
     stored=c.execute('SELECT p.archive FROM chat_media p WHERE p.message_id=?',(now[-1]['id'],)).fetchone()
     if row.get('artifact'):
      assert stored and stored[0];archives[now[-1]['id']]=V.artifact(stored[0],row)
     else:assert stored is None or stored[0] is None
     for mid,check in archives.items():assert hashlib.sha256(c.execute('SELECT archive FROM chat_media WHERE message_id=?',(mid,)).fetchone()[0]).hexdigest()==check['zip_sha']
    assert observed()==expected,(row['id'],observed(),expected)
    proof.append({'id':row['id'],'user':text,'answer':now[-1]['content'],'anchor':anchor,'history_count':len(now),'restart':bool(row.get('restart_before')),'trace_count':len(expected)})
    if page and a.proof_dir and (get or row.get('hold') or row.get('exact')):page.screenshot(path=str(a.proof_dir/(row['id']+'.png')))
   assert len(expected)==2 and len(last)==26 and len(archives)==1 and (project/'neutral.txt').read_bytes()==b'unchanged synthetic\n' and sorted(x.name for x in project.iterdir())==['neutral.txt'] and not external and not errors
   if page:assert len(requests)==13
   stop();assert journal(db)==last and observed()==expected
   print(json.dumps({'turns':proof,'exact_trace':expected,'old_history_preserved':True,'archives':archives,'actual_windows_chromium':not a.http_only,'browser_version':browser.version if browser else None},ensure_ascii=False,indent=2))
   print('PASS actual '+('authenticated host HTTP' if a.http_only else 'Windows Chromium UI')+' unfulfilled geometry ownership, 13 turns, 2 exact synthetic GET, 1 verified GLB, 2 process restarts, prior history unchanged.')
  finally:
   if page:page.close()
   if browser:browser.close()
   if pw:pw.stop()
   if p:
    if p.poll() is None:p.terminate();p.wait(timeout=10)
    p.stdout.close();p.stderr.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--http-only',action='store_true');p.add_argument('--project',type=Path);p.add_argument('--db',type=Path);p.add_argument('--trace',type=Path);p.add_argument('--proof-dir',type=Path);a=p.parse_args();child(a) if a.child else check(a)
