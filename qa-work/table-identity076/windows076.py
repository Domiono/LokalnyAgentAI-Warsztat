"""Actual Windows Chromium/chat_stream or explicit host-only authenticated HTTP QA."""
import argparse,contextlib,http.server,http.client,subprocess,threading,queue,tempfile,os,sys,json,sqlite3,urllib.parse,ipaddress
from pathlib import Path
import fixture076 as F
from common076 import validate,compare_marker
BASE='Podstawa poprzedniej odpowiedzi: dokładnie pokazane cytaty z rzeczywiście odczytanych źródeł.'
HOLD='Nie potwierdziłem konkretnego cytatu przypisanego do źródła w tej poprzedniej odpowiedzi.'
def child(a):
 import gui,web_search,public_web
 from agent import Workspace,Memory
 class Pinned(http.client.HTTPConnection):
  def __init__(self,h,port):super().__init__('127.0.0.1',port,timeout=2);self.public=h
  def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
 # Genuine loopback HTTP lower transport; unexpected public requests never leave fixture.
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
 trans=lambda h,ip,timeout:Pinned(h,sv.server_port)
 web_search.PinnedHTTPS=public_web.PinnedHTTPS=trans;web_search.pinned_ip=public_web.pinned_ip=lambda h:'93.184.216.34';gui.public_status=lambda:True
 try:gui.serve(gui.State(Workspace(a.project),Memory(str(a.db)),gui.PhotoOnlyModel(),False),True)
 finally:sv.shutdown();sv.server_close();t.join()
def api(url,route,data):
 u=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),{'Content-Type':'application/json','X-Agent-Token':u.fragment});r=c.getresponse();return r.status,r.read()
 finally:c.close()
def latest(db):
 with contextlib.closing(sqlite3.connect(db)) as c:
  rows=c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
  if len(rows)<2:return rows,None
  a=c.execute('SELECT detail FROM chat_anchors WHERE message_id=?',(rows[-1][0],)).fetchone();return rows,json.loads(a[0]) if a else None
def check(a):
 if not a.http_only:assert os.name=='nt'
 with tempfile.TemporaryDirectory(prefix='table-identity076-') as td:
  d=Path(td).resolve();project=d/'project';project.mkdir();db=d/'memory.sqlite';trace=d/'trace.txt';home=d/'home';home.mkdir()
  env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONUTF8':'1','PYTHONDONTWRITEBYTECODE':'1'}
  p=subprocess.Popen([sys.executable,'-u',str(Path(__file__).resolve()),'--child','--project',str(project),'--db',str(db),'--trace',str(trace)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8',errors='replace')
  q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
  pw=browser=page=None;url='';external=[];errors=[];requests=[]
  try:
   url=q.get(timeout=30).strip().split()[-1];u=urllib.parse.urlsplit(url);assert u.scheme=='http' and u.hostname=='127.0.0.1' and u.port and u.fragment
   if not a.http_only:
    from playwright.sync_api import sync_playwright,expect
    pw=sync_playwright().start();browser_path=os.environ.get("BOB_REVIEWED_SYSTEM_BROWSER076");assert browser_path and Path(browser_path).is_file();browser=pw.chromium.launch(headless=True,executable_path=browser_path);page=browser.new_page(viewport={'width':480,'height':920});expect.set_options(timeout=60000)
    def watch(req):
     split=urllib.parse.urlsplit(req.url)
     if split.scheme in ('http','https') and (split.hostname!='127.0.0.1' or split.port!=u.port):external.append(req.url)
     if req.method=='POST' and split.path=='/api/chat_stream':requests.append(req.post_data_json)
    page.on('request',watch);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda dia:dia.accept())
    with page.expect_response(lambda r:r.request.method=='POST' and urllib.parse.urlsplit(r.url).path=='/api/chat_history',timeout=60000) as initial:page.goto(url,wait_until='domcontentloaded')
    assert initial.value.status==200;expect(page.locator('#chat-send')).to_be_enabled()
    hist=page.locator('#chat-history .bubble');expect(hist).to_have_count(0)
   expected=[];proof=[]
   def observed():return [json.loads(x) for x in trace.read_text().splitlines()]
   def send(text,marker,scope='local_only'):
    if page is not None:
     before=hist.count();select=page.locator('#turn-ceiling071');select.select_option(scope);expect(select).to_have_value(scope);page.locator('#chat-input').fill(text);page.locator('#chat-send').click()
     expect(hist).to_have_count(before+2);expect(hist.last).to_contain_text(marker);expect(page.locator('#chat-send')).to_be_enabled();assert requests[-1]['text']==text and requests[-1]['network_ceiling071']==scope
    else:
     code,raw=api(url,'chat_stream',{'text':text,'network_ceiling071':scope});assert code==200
     replies=[x['result'] for x in map(json.loads,raw.splitlines()) if 'result' in x];assert len(replies)==1 and marker in replies[0]['answer']
    stored='Porównaj wiarygodność źródeł S1 i S2.' if text=='Czy zrodla S1 i S2 mowia to samo?' else text
    rows,anchor=latest(db);assert rows[-2][1:]==('user',stored) and rows[-1][1]=='assistant' and marker in rows[-1][2],rows[-2:]
    if page is not None:
     # Actual chatRender intentionally moves the trailing source list into URL buttons/links.
     # Verify the full rendered message body and every exact source target separately.
     expected_body=rows[-1][2]
     sources=anchor.get('sources',[]) if isinstance(anchor,dict) and anchor.get('kind')=='research' else []
     if sources:expected_body=expected_body.split('Źródła odczytane przez Boba:',1)[0].strip()
     msg=hist.last.locator(':scope > div').first
     assert ' '.join(expected_body.split())==' '.join(msg.inner_text().split())
     if sources:
      links=hist.last.locator('a[title][href^="https://"]')
      expect(links).to_have_count(len(sources))
      assert [links.nth(i).get_attribute('href') for i in range(len(sources))]==sources
    return rows[-1][2],anchor
   def clear():
    if page is not None:
     page.locator('#tools-toggle').click();page.locator('#chat-clear').click();expect(hist).to_have_count(0)
     if not page.locator('#chat-input').is_visible():page.locator('#tools-toggle').click()
    else:
     code,_=api(url,'chat_clear',{});assert code==200
    assert latest(db)[0]==[]
   for c in F.CASES:
    q=F.query(c);held,_=send(q,'nie wysyłam publicznych');assert observed()==expected
    initial,anchor=send(q,'Jawne nagłówki kolumn','legacy');expected+=F.expected(c);assert observed()==expected
    follow='Czy zrodla S1 i S2 mowia to samo?'
    answer,after=send(follow,compare_marker(c));assert observed()==expected
    rows=validate(c,initial,anchor,answer,after)
    if page is not None:
     for row in rows:
      for line in row['lines']:expect(hist.last).to_contain_text(line)
     if a.proof_dir:page.screenshot(path=str(a.proof_dir/(c['id']+'.png')))
    send('Oblicz 7+5*2','= 17');old,_=send(follow,'Potrzebuję odpowiedzi z potwierdzonymi odczytami')
    assert all(u not in old for u in F.urls(c)) and observed()==expected
    clear();old,_=send(follow,'Potrzebuję odpowiedzi z potwierdzonymi odczytami')
    assert all(u not in old for u in F.urls(c)) and observed()==expected
    clear()
    proof.append({'id':c['id'],'initial':initial,'anchor':anchor,'answer':answer,'pairs':rows,'stale_owner_held':True,'reset_held':True})
   assert expected==F.TRACE and observed()==expected and len(proof)==4 and sum(len(x['pairs']) for x in proof)==2
   assert not external and not errors
   if page is not None:assert len(requests)==24,len(requests)
   code,_=api(url,'close',{});assert code==200;p.wait(timeout=20);assert p.returncode==0
   data={'cases':proof,'exact_trace':expected,'local_only_extra_gets':0,'history_reset_held':True,'unrelated_hold':True,'actual_windows_chromium':not a.http_only,'browser_version':browser.version if browser else None}
   if a.proof_dir:
    native=a.proof_dir.parent/'native-runtime';native.mkdir(exist_ok=True)
    label='host' if a.http_only else 'chromium'
    for record in proof:
     text=json.dumps(record,ensure_ascii=False,indent=2);assert len(text.encode())<=32768
     (native/('table-identity076-'+label+'-'+record['id']+'.txt')).write_text(text,encoding='utf-8')
    data={**data,'cases':[x['id'] for x in proof],'exact_pairs':2}
   print(json.dumps(data,ensure_ascii=False,indent=2))
   print('PASS actual '+('authenticated host HTTP' if a.http_only else 'Windows Chromium UI')+' table identity comparison two exact pairs, two holds, 12 synthetic GET and local zero; owner reset.')
  finally:
   if browser:browser.close()
   if pw:pw.stop()
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   p.stdout.close();p.stderr.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--child',action='store_true');p.add_argument('--http-only',action='store_true');p.add_argument('--project',type=Path);p.add_argument('--db',type=Path);p.add_argument('--trace',type=Path);p.add_argument('--proof-dir',type=Path);a=p.parse_args();child(a) if a.child else check(a)
