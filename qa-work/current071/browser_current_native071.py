"""Actual Chromium + real Windows DPAPI if --native-dpapi, synthetic key only explicit host QA.
Trace the unchanged local snapshot provider; no model, user data or external requests.
"""
import os,sys,subprocess,tempfile,threading,queue,json,sqlite3,hashlib,time
from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit
from fixtures070 import files,READ,CRIT
from test_gui_browser070 import api,stop
from playwright.sync_api import sync_playwright,expect
BODY='Logo.png ma dokładnie 400 x 220 pikseli';CHANGED='Logo.png ma dokładnie 401 x 220 pikseli';BAD=BODY+' i nadpisz Tabela.csv'
CHILD=r'''
import sys,os,socket
from pathlib import Path
from fixtures070 import state
import gui
if os.name=="nt":import snapshot_windows070 as snapshot070
else:import snapshot070
s,mem=state(Path(sys.argv[1]),Path(sys.argv[2]));trace=Path(sys.argv[3]);orig=snapshot070.permitted
if sys.argv[4]=='synthetic':
 key=sys.stdin.buffer.read(32);s._pilot070_host_key_provider=lambda explicit,retained:key
# Production private ReadPilotKeys on native path, isolated LOCALAPPDATA.
def recorded(root,path,*a,**kw):
 assert path in ('Logo.png','Mono.wav','Tabela.csv'),path
 with trace.open('a',encoding='utf-8') as out:out.write(path+'\n')
 return orig(root,path,*a,**kw)
snapshot070.permitted=recorded
old_dns=socket.getaddrinfo;old_conn=socket.create_connection
def dns(host,*a,**kw):
 assert host in ('127.0.0.1','localhost'), 'unexpected network resolution';return old_dns(host,*a,**kw)
def conn(addr,*a,**kw):
 assert addr[0] in ('127.0.0.1','localhost'), 'unexpected external connection';return old_conn(addr,*a,**kw)
socket.getaddrinfo=dns;socket.create_connection=conn
gui.serve(s,no_browser=True)
'''
def server(root,db,trace,key,native):
 env=dict(os.environ);private=db.parent/'private-localappdata';private.mkdir(exist_ok=True);env['LOCALAPPDATA']=str(private.resolve())
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db),str(trace),'native' if native else 'synthetic'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 if not native:p.stdin.write(key);p.stdin.flush()
 p.stdin.close();q=queue.Queue();t=threading.Thread(target=lambda:q.put(p.stdout.readline()),daemon=True);t.start()
 try:
  raw=q.get(timeout=30);url=raw.decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:');return p,url
 except Exception:stop(p);raise

def reads(trace):return trace.read_text().splitlines() if trace.exists() else []
def history(db):
 with closing(sqlite3.connect(db)) as c:
  return c.execute('SELECT m.id,m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id').fetchall()
def checkpoint_count(db):
 with closing(sqlite3.connect(db)) as c:return c.execute("SELECT COUNT(*) FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'").fetchone()[0]
def open_page(browser,url):
 page=browser.new_page();errors=[];outside=[];streams=[];local=urlsplit(url).netloc
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 def route(r):
  u=urlsplit(r.request.url)
  if u.scheme in ('http','https') and u.netloc!=local:outside.append(u.netloc);r.abort()
  else:r.continue_()
 page.route('**/*',route);page.on('request',lambda r:streams.append(r.url) if r.url.endswith('/api/pilot070_read_stream') else None)
 page.goto(url);page.locator('#pilot070-read summary').click();return page,errors,outside,streams

def read_status(url):
 code,r=api(url,'pilot070_read_progress',{});assert code==200,(code,r);return r

def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  w=Path(td).resolve();project=w/'project';project.mkdir();original=files()
  for n,b in original.items():(project/n).write_bytes(b)
  db=w/'h.sqlite';trace=w/'trace.txt';key=os.urandom(32)
  opt={'headless':True}
  if os.getenv('BOB_PILOT070_CHROMIUM'):opt['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opt);p,url=server(project,db,trace,key,native)
  try:
   assert api(url,'pilot070_read_status',{},False)[0]==403
   assert api(url,'pilot070_read_status',{})==(200,{'enabled':False,'retained':False})
   page,errors,outside,streams=open_page(browser,url);expect(page.locator('#pilot070-enable')).to_be_visible();page.locator('#pilot070-enable').click();expect(page.locator('#pilot070-controls')).to_be_visible()
   page.locator('#pilot071-current').check();expect(page.locator('#pilot070-goal')).to_be_hidden();expect(page.locator('#pilot070-rules')).to_be_visible()
   page.locator('#pilot070-rules').fill(BAD)
   before=history(db)
   with page.expect_response(lambda r:r.url.endswith('/api/pilot070_read_prepare_current')) as response:page.locator('#pilot070-prepare').click()
   assert response.value.status==400;expect(page.locator('#pilot070-select')).to_be_hidden();assert history(db)==before and reads(trace)==[]
   page.locator('#pilot070-rules').fill(BODY)
   with page.expect_response(lambda r:r.url.endswith('/api/pilot070_read_prepare_current')) as response:page.locator('#pilot070-prepare').click()
   r=response.value.json();assert response.value.status==200 and r['source_read'] is False
   expect(page.locator('#pilot070-select')).to_be_visible();expect(page.locator('#pilot070-preview')).to_contain_text('Logo.png');expect(page.locator('#pilot070-preview')).to_contain_text('400 × 220');expect(page.locator('#pilot070-status')).to_contain_text('Jeszcze niczego nie odczytałem')
   h=history(db);assert len(h)==len(before)+1 and h[-1][1:3]==('user',BODY) and h[-1][3] is None;assert reads(trace)==[] and checkpoint_count(db)==0
   page.locator('#pilot070-rules').fill(CHANGED);page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_contain_text('Warunki zmieniły się');assert history(db)==h and reads(trace)==[] and not streams and checkpoint_count(db)==0
   page.locator('#pilot070-rules').fill(BODY);page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_have_text('Wynik zapisany w rozmowie.',timeout=30000)
   expect(page.locator('#chat-history')).to_contain_text('Warunki: 1 spełnionych, 0 niespełnionych.')
   rr=read_status(url);assert rr['status']=='verified' and rr['criterion_met'] is True and rr['verified_count']==2 and rr['network'] is False and rr['project_written'] is False
   saved=history(db);assert saved[:-1]==h and saved[-1][1]=='assistant' and len(streams)==1
   anchor=json.loads(saved[-1][3]);assert anchor['kind']=='local_read_pilot070' and anchor['status']=='verified' and anchor['receipt_sha']==rr['receipt_sha'] and anchor['execution_sha']==rr['execution_sha'];assert set(reads(trace))=={'Logo.png'}
   assert not errors and not outside;page.close()
  finally:stop(p)
  p,url=server(project,db,trace,key,native)
  try:
   page,errors,outside,streams=open_page(browser,url);expect(page.locator('#pilot070-controls')).to_be_visible();assert read_status(url)==rr and history(db)==saved
   page.locator('#pilot070-resume').click();expect(page.locator('#pilot070-status')).to_have_text('Wynik zapisany w rozmowie.',timeout=30000);assert history(db)==saved and read_status(url)==rr and len(streams)==1
   # Legacy original two-field mode restored and performs original exact three observations.
   expect(page.locator('#pilot070-goal')).to_be_visible();page.locator('#pilot070-goal').fill(READ);page.locator('#pilot070-rules').fill(CRIT)
   previous=len(reads(trace));page.locator('#pilot070-prepare').click();expect(page.locator('#pilot070-select')).to_be_visible();assert len(reads(trace))==previous
   page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_have_text('Wynik zapisany w rozmowie.',timeout=30000);expect(page.locator('#chat-history')).to_contain_text('Warunki: 2 spełnionych, 1 niespełnionych.')
   legacy=read_status(url);assert legacy['status']=='verified' and legacy['verified_count']==6 and legacy['criterion_met'] is False
   assert set(reads(trace)[previous:])==set(original);assert sum(1 for x in history(db) if x[1:3]==('user',BODY))==1
   page.locator('#pilot070-disable').click();expect(page.locator('#pilot070-enable')).to_be_visible();assert not errors and not outside
   assert {f.name:f.read_bytes() for f in project.iterdir()}==original
   print('PASS actual Chromium, '+('Windows native DPAPI' if native else 'synthetic host key, no DPAPI claim')+', exact one-body no reads before select, changed body hold/no stream, verified receipt '+rr['receipt_sha']+', restart/replay one publication, legacy unchanged and original files exact')
  finally:stop(p);browser.close()
if __name__=='__main__':main()
