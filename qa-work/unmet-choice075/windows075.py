"""Actual localhost authenticated UI. Linux installed Chromium or Windows pinned browser (no model)."""
import os,sys,json,tempfile,sqlite3,subprocess,http.client,urllib.parse,threading,queue,contextlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parents[2]; B=ROOT/'bob-python'; O=B
assert os.name=='nt' and os.environ.get('BOB_DISPOSABLE_HISTORY')=='1'
def raw(db):
 if not db.exists():return []
 with contextlib.closing(sqlite3.connect(db)) as c:return c.execute("SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id").fetchall()
def api(url,route,data,auth=True):
 u=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(u.hostname,u.port,timeout=60)
 try:
  h={'Content-Type':'application/json'}
  if auth:h['X-Agent-Token']=u.fragment
  c.request('POST','/api/'+route,json.dumps(data,ensure_ascii=False).encode(),h);r=c.getresponse();return r.status,json.loads(r.read())
 finally:c.close()
CHILD=r'''
import sys,os,socket
from pathlib import Path
from agent import Workspace,Memory
# HTTPServer.server_bind asks getfqdn for its exact loopback listener.
# Avoid that reverse DNS call rather than grant any DNS/socket permission.
_fqdn=socket.getfqdn
socket.getfqdn=lambda name="": "127.0.0.1" if name=="127.0.0.1" else _fqdn(name)
from gui import State,PhotoOnlyModel,serve
def audit(event,args):
 if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):
  raise AssertionError('No outbound network, model or unrelated process')
sys.addaudithook(audit)
st=State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),PhotoOnlyModel(),False)
st._public070_host_key_provider=lambda *a:b'q'*32
serve(st,True)
'''
with tempfile.TemporaryDirectory(prefix='unmet-choice075-') as td,sync_playwright() as pw:
 d=Path(td);p=d/'project';p.mkdir();(p/'neutral.txt').write_bytes(b'synthetic scope\n');db=d/'db.sqlite';home=d/'home';home.mkdir()
 env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(home),'APPDATA':str(home),'PYTHONPATH':os.pathsep.join(map(str,[O,B])),'PYTHONDONTWRITEBYTECODE':'1','PYTHONUTF8':'1'}
 opts={'headless':True,'args':['--disable-background-networking','--disable-component-update','--no-first-run','--disable-default-apps','--disable-sync','--no-default-browser-check']}
 
 browser=pw.chromium.launch(**opts);external=[];errors=[];requests=[];process=None;page=None;url=None
 def launch():
  global process,page,url,hist
  url=None
  process=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(p),str(db)],cwd=str(d),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,encoding='utf-8')
  q=queue.Queue();threading.Thread(target=lambda:q.put(process.stdout.readline()),daemon=True).start()
  line=q.get(timeout=20).strip();prefix='Otwórz ten prywatny lokalny adres: '
  if not line.startswith(prefix):raise RuntimeError('QA_CHILD_STARTUP_NO_ENDPOINT')
  candidate=line[len(prefix):];u=urllib.parse.urlsplit(candidate)
  if u.scheme!='http' or u.hostname!='127.0.0.1' or not u.port or not u.fragment:raise RuntimeError('QA_CHILD_STARTUP_INVALID_ENDPOINT')
  url=candidate
  page=browser.new_page(viewport={'width':480,'height':920})
  def intercept(route):
   t=urllib.parse.urlsplit(route.request.url)
   if t.scheme in ('http','https') and (t.hostname!='127.0.0.1' or t.port!=u.port):external.append(route.request.url);route.abort();return
   route.continue_()
  def saw(req):
   t=urllib.parse.urlsplit(req.url)
   if req.method=='POST' and t.path in ('/api/chat_stream','/api/chat_unmet_choice075'):requests.append((t.path,req.post_data_json))
  page.route('**/*',intercept);page.on('request',saw);page.on('pageerror',lambda e:errors.append(str(e)))
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_history'),timeout=60000) as ready:page.goto(url,wait_until='domcontentloaded')
  assert ready.value.status==200;hist=page.locator('#chat-history .bubble');expect(page.locator('#chat-send')).to_be_enabled();expect(hist).to_have_count(len(raw(db)))
 def stop():
  global process,page,url
  if page:page.close();page=None
  if process:
   try:
    if process.poll() is None and url is not None:
     status,_=api(url,'close',{});assert status==200;process.wait(timeout=20);assert process.returncode==0
    elif process.poll() is None:
     process.terminate();process.wait(timeout=20)
   finally:
    if process.poll() is None:process.kill();process.wait(timeout=20)
    process.stdout.close();process.stderr.close();process=None;url=None
 def send(text,marker):
  n=len(raw(db));page.locator('#chat-input').fill(text)
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_stream'),timeout=60000) as sent:page.locator('#chat-send').click()
  assert sent.value.status==200;expect(hist).to_have_count(n+2);expect(hist.last).to_contain_text(marker);expect(page.locator('#chat-send')).to_be_enabled()
 def button(name):return hist.last.get_by_role('button',name=name,exact=True)
 try:
  launch();assert raw(db)==[]
  g='Zrób model 3D zadaszonego przejścia między pawilonami';t='Chciałbym w nim wiszący detal.'
  send(g,'Nie powstał model 3D');send(t,'Ostatnie niezakończone polecenie')
  expect(button('Kontynuuj ten sam cel')).to_be_visible();expect(button('Zakończ ten cel')).to_be_visible()
  before=raw(db);n=len(requests);input=page.locator('#chat-input');input.fill('Nowy niezatwierdzony tekst')
  button('Kontynuuj ten sam cel').click();expect(hist.last).to_contain_text('Masz rozpoczętą wiadomość');expect(input).to_have_value('Nowy niezatwierdzony tekst')
  assert len(requests)==n and raw(db)==before
  input.fill('')
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_unmet_choice075')) as r:button('Kontynuuj ten sam cel').click()
  assert r.value.status==200;expect(hist.last).to_contain_text('Wybrano dalszy ciąg');expect(hist.last).to_contain_text(g);expect(hist.last).to_contain_text(t);expect(button('Kontynuuj ten sam cel')).to_have_count(0)
  expect(input).to_have_value('');expect(page.locator('#chat-send')).to_be_enabled()
  after=raw(db);assert len(after)==len(before) and after[:-1]==before[:-1] and after[-1][:-1]==before[-1][:-1]
  assert len(requests)==n+1 and requests[-1][0]=='/api/chat_unmet_choice075';old=requests[-1][1]
  assert api(url,'chat_unmet_choice075',old)[0]==400 and raw(db)==after
  stop();launch();assert raw(db)==after and api(url,'chat_unmet_choice075',old)[0]==400
  expect(hist.last).to_contain_text('Wybrano dalszy ciąg');expect(button('Kontynuuj ten sam cel')).to_have_count(0)
  send('Dopracuj','Nadal chodzi o polecenie');expect(hist.last).to_contain_text(g);expect(hist.last).to_contain_text(t)
  g2='Zrób model 3D dekoracyjnego wodotrysku z czterema dyszami';t2='Chciałbym, żeby był niższy.'
  send(g2,'Nie powstał model 3D');send(t2,'Ostatnie niezakończone polecenie')
  before=raw(db)
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_unmet_choice075')) as r:button('Zakończ ten cel').click()
  assert r.value.status==200;expect(hist.last).to_contain_text('Zakończono niezrealizowany cel');expect(button('Zakończ ten cel')).to_have_count(0)
  after=raw(db);assert len(after)==len(before) and after[:-1]==before[:-1] and after[-1][:-1]==before[-1][:-1]
  stop();launch();assert raw(db)==after;expect(hist.last).to_contain_text('Zakończono niezrealizowany cel')
  send('Kontynuuj','Nie mam potwierdzonego wykonania tego zadania');assert g2 not in hist.last.inner_text()
  send('Ile wynosi 21 razy 3?','= 63')
  g3='Zrób model 3D przestrzennej rzeźby parkowej';t3='A może powiększyć jej podstawę?'
  send(g3,'Nie powstał model 3D');send(t3,'Ostatnie niezakończone polecenie')
  before=raw(db);assert api(url,'pilot070_public_enable',{'confirmation':True})[0]==200
  data={'url_a':'https://example.org/a','url_b':'https://example.org/b','topic':'syntetyczny parametr','phrase':'próbka','measure_before':'','measure_unit':'','measure_after':''}
  code,peer=api(url,'pilot070_public_prepare',data);assert code==200 and peer['network_started'] is False
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/chat_unmet_choice075')) as r:button('Zakończ ten cel').click()
  assert r.value.status==400;expect(hist.last).to_contain_text('Ten wybór nie jest już aktualny');assert raw(db)==before
  assert api(url,'pilot070_public_discard',{'confirmation':True,'token':peer['token']})[0]==200
  assert api(url,'chat_unmet_choice075',requests[-1][1])[0]==400 and raw(db)==before
  assert not errors and not external and (p/'neutral.txt').read_bytes()==b'synthetic scope\n'
  assert sum(x[0]=='/api/chat_unmet_choice075' for x in requests)==3
  print(json.dumps({'actual_chromium':browser.version,'choice_requests':3,'accepted':2,'stale_peer_held':1,'new_draft_zero_request':True,'process_restarts':2,'raw_history_unchanged_except_current_sidecar':True,'external_requests':external,'page_errors':errors,'independent_calc':63},ensure_ascii=False,indent=2))
  print('PASS actual authenticated Chromium unresolved goal choice, no automatic dispatch, restart and stale owner.')
 finally:
  active_failure=sys.exc_info()[0] is not None
  try:stop()
  except Exception:
   if not active_failure:raise
   print('QA_CHILD_CLEANUP_FAILURE_AFTER_PRIMARY',flush=True)
  finally:browser.close()
