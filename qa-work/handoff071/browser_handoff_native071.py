"""Actual Windows DPAPI / Chromium handoff, synthetic data only. No injected key."""
import sys,os,subprocess,tempfile,threading,queue,json,hashlib,time,sqlite3,io,zipfile,base64
from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect
from browser_program_pilot070 import api,stop
from collection_advisory_cases071 import COL_FORM,DOC_FORM,COL_TEXT,DOC_TEXT
from test_program_pilot_ui070 import FORM,GOAL
import program_backend071 as backend
assert sys.platform=='win32' and '--native-dpapi' in sys.argv
source=(Path(__file__).parent/'locked.json').read_bytes();assert hashlib.sha256(source).hexdigest()=='22a2e7020f455c37e279d8ada6f7eda5e0915422f1b7118b4e8fdd8a7e34977f'
CASES={x['id']:x for x in json.loads(source)}
FORMS={'documents':(DOC_TEXT,DOC_FORM),'collection':(COL_TEXT,COL_FORM),'numeric':(GOAL,FORM)}
CHILD=r'''
import sys,os,socket,base64,json,hashlib
from pathlib import Path
import gui,agent
trace=Path(sys.argv[3])
old_dns=socket.getaddrinfo;old_conn=socket.create_connection
def cut(kind):
 with trace.open('a',encoding='utf-8') as f:f.write(kind+'\n')
 raise OSError('synthetic QA external transport cut')
def dns(host,*a,**k):
 if host not in ('127.0.0.1','localhost'):return cut('DNS')
 return old_dns(host,*a,**k)
def conn(addr,*a,**k):
 if addr[0] not in ('127.0.0.1','localhost'):return cut('CONNECT')
 return old_conn(addr,*a,**k)
socket.getaddrinfo=dns;socket.create_connection=conn
s=gui.State(agent.Workspace(Path(sys.argv[1])),agent.Memory(sys.argv[2]),gui.PhotoOnlyModel(),network=False)
# QA-only transparent observer of actual authenticated stream_chat invocations.
# The real Handler emits and flushes every frame to its original socket writer.
# Headers are written BEFORE the observer attaches, no credential is captured.
original_stream=gui.Handler.stream_chat
stream_trace=Path(sys.argv[2]).parent/'chat-stream-frames.jsonl'
class BodyTee:
 def __init__(self,writer):
  self.writer=writer;self.pending=[];self.sent=[];self.size=0;self.bad=False
 def __getattr__(self,name):return getattr(self.writer,name)
 def write(self,data):
  n=self.writer.write(data)
  if n!=len(data):self.bad=True
  self.size+=len(data)
  if self.size<=2*1024*1024:self.pending.append(bytes(data))
  else:self.bad=True
  return n
 def flush(self):
  self.writer.flush()
  self.sent.extend(self.pending);self.pending.clear()
def record_stream(handler,state,body):
 assert handler.path=='/api/chat_stream'
 writer=handler.wfile;end=handler.end_headers;tee=BodyTee(writer);started=False
 def after_headers():
  nonlocal started
  end();started=True;handler.wfile=tee
 handler.end_headers=after_headers
 try:
  return original_stream(handler,state,body)
 finally:
  handler.wfile=writer;handler.end_headers=end
  raw=b''.join(tee.sent)
  record={'request':{k:body.get(k) for k in ('text','turn_epoch068','network_ceiling071')},
          'valid':started and not tee.bad and not tee.pending and handler.close_connection and len(raw)==tee.size,
          'body':base64.b64encode(raw).decode('ascii'),'sha256':hashlib.sha256(raw).hexdigest()}
  with stream_trace.open('a',encoding='utf-8') as f:f.write(json.dumps(record,ensure_ascii=False)+'\n')
gui.Handler.stream_chat=record_stream
gui.serve(s,no_browser=True)
'''
def server(root,db,trace):
 env=dict(os.environ);private=db.parent/'private-localappdata';private.mkdir(exist_ok=True);env['LOCALAPPDATA']=str(private.resolve())
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db),str(trace)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 q=queue.Queue();threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True).start()
 try:
  url=q.get(timeout=30).decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:');return p,url
 except Exception:stop(p);raise
def action(url,name,data):
 code,raw=api(url,name,data);assert code==200,(name,code,raw);return json.loads(raw)
def db_history(db):
 with closing(sqlite3.connect(db)) as c:
  return c.execute("SELECT id,role,content FROM chat_messages ORDER BY id").fetchall()
def history(url):return action(url,'chat_history',{})['history']
def seed(url,profile):
 q,form=FORMS[profile];p=action(url,'pilot070_program_manual',{'objective':q,'form':form});assert p['status']=='advisory_only'
 r=action(url,'pilot070_program_select',{'token':p['token'],'graph_sha':p['graph_sha'],'confirmation':True});assert r['saved'] is False
 k=action(url,'pilot070_program_keep',{'token':r['token'],'source_sha':r['source_sha'],'confirmation':True});assert k['status']=='source_ready' and k['project_written'] is False
 code,raw=api(url,'pilot070_program_download',{'id':k['id']});assert code==200 and backend.valid_archive(raw,k['anchor'])
 assert hashlib.sha256(raw).hexdigest()==k['anchor']['source_sha'];return raw,k['id']
def open_page(browser,url,db):
 page=browser.new_page(accept_downloads=True);errors=[];outside=[];selections=[];origin=urlsplit(url).netloc
 page.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  u=urlsplit(r.request.url)
  if u.scheme in ('http','https') and u.netloc!=origin:outside.append(u.netloc);r.abort()
  else:r.continue_()
 page.route('**/*',route);page.on('request',lambda r:selections.append(r.post_data_json) if r.url.endswith('/api/pilot071_program_handoff_select') else None)
 open_authenticated(page,url,db)
 return page,errors,outside,selections
def open_authenticated(page,url,db):
 # Bob deliberately erases the launch fragment. Reloading the tokenless
 # address is not authenticated. Re-enter the private launch URL in a
 # fresh document, exactly as the session-help instructions require.
 rows=db_history(db)
 page.goto('about:blank')
 with page.expect_response(lambda r:r.url.endswith('/api/chat_history') and r.request.method=='POST') as rr:
  page.goto(url)
 assert rr.value.status==200
 assert [(x['role'],x['content']) for x in rr.value.json()['history']]==[x[1:] for x in rows]
 expect(page.locator('#session-help')).to_be_hidden()
 expect(page.locator('#chat-send')).to_be_enabled()
 assert db_history(db)==rows
 hydrate(page,db)
def hydrate(page,db):
 rows=db_history(db);expect(page.locator('#chat-history .bubble')).to_have_count(len(rows))
 if rows:expect(page.locator('#chat-history .bubble').last).to_contain_text(rows[-1][2])
def stream_records(db):
 trace=db.parent/'chat-stream-frames.jsonl'
 return [json.loads(line) for line in trace.read_text(encoding='utf-8').splitlines()] if trace.exists() else []
def stream_result(record,request):
 assert record['valid'] is True and record['request']==request
 raw=base64.b64decode(record['body'],validate=True)
 assert raw and raw.endswith(b'\n') and hashlib.sha256(raw).hexdigest()==record['sha256']
 rows=[json.loads(line) for line in raw.decode('utf-8').splitlines() if line.strip()]
 assert rows and sum('result' in row for row in rows)==1 and 'result' in rows[-1] and not any('error' in row for row in rows)
 return rows[-1]['result']
def send(page,url,db,q,expected=None):
 before=db_history(db);seen=stream_records(db);requests=[]
 page.locator('#chat-input').fill(q)
 def record(r):
  if r.url.endswith('/api/chat_stream') and r.method=='POST':requests.append(r.post_data_json)
 page.on('request',record)
 try:
  with page.expect_response(lambda r:r.url.endswith('/api/chat_stream') and r.request.method=='POST') as rr:page.locator('#chat-send').click()
  assert rr.value.status==200 and rr.value.headers['content-type'].startswith('application/x-ndjson')
  expect(page.locator('#chat-send')).to_be_enabled(timeout=40000);hydrate(page,db)
  # This authenticated non-executing history read is a barrier on the
  # single-threaded host. The original streaming handler and tee have returned.
  h=db_history(db);assert [(x['role'],x['content']) for x in history(url)]==[x[1:] for x in h]
  records=stream_records(db);assert records[:-1]==seen and len(records)==len(seen)+1
  assert len(requests)==1 and requests[0]==rr.value.request.post_data_json and requests[0]['text']==q
  result=stream_result(records[-1],requests[0])
  assert len(h)==len(before)+2 and h[-2][1:]==('user',q) and h[-1][1]=='assistant'
  if expected:assert expected in h[-1][2],h[-1][2]
  assert h[-1][2]==result['answer']
  return result
 finally:page.remove_listener('request',record)
def download(page,action_name,expected_raw,w):
 label='Zbuduj lokalny APK testowy' if action_name=='build' else 'Pobierz te źródła ZIP'
 with page.expect_download(timeout=180000) as download_info:page.get_by_role('button',name=label,exact=True).click()
 f=w/('built-'+str(time.monotonic_ns())+'.zip');download_info.value.save_as(f);raw=f.read_bytes()
 if action_name=='download':assert raw==expected_raw
 else:
  a=backend.anchor(raw,'apk_ready',expected_raw);assert backend.verified_apk(raw,a)
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   proof=json.loads(z.read('build-proof.json'));assert proof['source_sha']==hashlib.sha256(expected_raw).hexdigest();assert proof['signature_verified'] is True and proof['installed'] is False and proof['device_tested'] is False
 return raw
def no_action(page):expect(page.locator('[data-program-handoff071]')).to_have_count(0)
def main():
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve();project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched');db=w/'chat.sqlite';trace=w/'outbound.txt'
  opt={'headless':True}
  if os.getenv('BOB_PILOT070_CHROMIUM'):opt['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opt);p,url=server(project,db,trace);proof=[]
  try:
   page,errors,outside,selections=open_page(browser,url,db)
   assert action(url,'pilot070_program_status',{})=={'enabled':False,'saved':[]}
   action(url,'pilot070_program_enable',{'confirmation':True})
   doc,_=seed(url,'documents');before=db_history(db);assert len(before)==2
   # Deliberately reproduce the no-fragment reload once: fail closed,
   # preserve exact history, then follow the existing session-help flow.
   page.reload();expect(page.locator('#session-help')).to_be_visible()
   expect(page.locator('#chat-history .bubble')).to_have_count(0)
   assert db_history(db)==before and api(url,'chat_history',{},False)[0]==403
   open_authenticated(page,url,db)
   page.locator('#turn-ceiling071').select_option('local_only')
   for i,q in enumerate(CASES['a01']['turns']):
    n=len(selections);r=send(page,url,db,q,'Potwierdzone źródła ZIP programu');assert len(selections)==n and r['program_handoff071']['actions']
    if i==0:assert r['network_ceiling071']=='local_only';expect(page.locator('#turn-ceiling071')).to_have_value('legacy')
   assert backend.toolchain_status(doc),'Windows QA local SDK/JDK required for actual handoff build'
   assert r['program_handoff071']['actions']==['build','download']
   # Real local compiler through exact contextual UI action, no install.
   built=download(page,'build',doc,w);assert len(selections)==1 and selections[-1]['action']=='build' and selections[-1]['confirmation'] is True
   proof.append({'profile':'documents','source_sha':hashlib.sha256(doc).hexdigest(),'build_sha':hashlib.sha256(built).hexdigest(),'proof':json.loads(zipfile.ZipFile(io.BytesIO(built)).read('build-proof.json'))})
   # No auto retry; reopen exact adjacent source after restart via ordinary question.
   prior=db_history(db);page.close();assert not outside and not errors;stop(p);p=None
   p,url=server(project,db,trace);page,errors,outside,selections=open_page(browser,url,db);assert db_history(db)==prior
   for q,expected in zip(CASES['a04']['turns'],['nie uruchomienie na telefonie','Instalacja jest osobnym działaniem']):
    r=send(page,url,db,q,expected);assert r['program_handoff071']['actions']==['download']
   download(page,'download',doc,w)
   r=send(page,url,db,CASES['a07']['turns'][0],'Potwierdzone źródła ZIP');old=r['program_handoff071']['token']
   send(page,url,db,CASES['a07']['turns'][1]);no_action(page)
   assert api(url,'pilot071_program_handoff_select',{'token':old,'action':'download','confirmation':True})[0]==400
   r=send(page,url,db,CASES['a07']['turns'][2],'Najpierw ustalmy, o którą aplikację chodzi');assert 'program_handoff071' not in r;no_action(page)
   col,_=seed(url,'collection');open_authenticated(page,url,db)
   for q in CASES['a02']['turns']:
    n=len(selections);r=send(page,url,db,q,'Potwierdzone źródła ZIP programu');assert len(selections)==n
   assert backend.toolchain_status(col);built=download(page,'build',col,w)
   proof.append({'profile':'collection','source_sha':hashlib.sha256(col).hexdigest(),'build_sha':hashlib.sha256(built).hexdigest(),'proof':json.loads(zipfile.ZipFile(io.BytesIO(built)).read('build-proof.json'))})
   r=send(page,url,db,CASES['a05']['turns'][0],'Rozdzielmy przygotowanie programu');assert 'program_handoff071' not in r;no_action(page)
   num,_=seed(url,'numeric');open_authenticated(page,url,db)
   for q in CASES['a03']['turns']:r=send(page,url,db,q,'Potwierdzone źródła ZIP programu')
   offer=r['program_handoff071'];d={'token':offer['token'],'action':'download','confirmation':True}
   assert api(url,'pilot071_program_handoff_select',d,False)[0]==403
   assert api(url,'pilot071_program_handoff_select',{**d,'confirmation':False})[0]==400
   download(page,'download',num,w)
   assert api(url,'pilot071_program_handoff_select',d)[0]==400
   r=send(page,url,db,CASES['a06']['turns'][0],'Czy chodzi o pobranie źródeł');assert 'program_handoff071' not in r;no_action(page)
   send(page,url,db,CASES['a08']['turns'][0],'Przygotowałem działające źródła prostego czytnika DOCX')
   r=send(page,url,db,CASES['a08']['turns'][1]);assert 'program_handoff071' not in r;no_action(page)
   assert not errors and not outside and not trace.exists(),(errors,outside,trace.read_text() if trace.exists() else '')
   assert (project/'original.txt').read_bytes()==b'untouched'
   page.close()
  finally:
   if p is not None:stop(p)
   browser.close()
  out=Path('result');out.mkdir(exist_ok=True);(out/'handoff-windows-native.json').write_text(json.dumps(proof,indent=2),encoding='utf-8')
  print('PASS actual Windows DPAPI/Chromium locked8 handoff, signed document/collection APK builds after explicit click only, exact source ZIP, restart and stale/mixed/unknown holds; unchanged source, zero external attempts.')
if __name__=='__main__':main()
