
"""Native Windows only; actual DPAPI and Chromium; no external service or real user data.
Run in fresh isolated QA tree with candidate four-file overlay and BOB_NATIVE_REVIEW077=1.
"""
import os,sys,json,time,subprocess,tempfile,hashlib,sqlite3,threading,queue
from importlib.metadata import version
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from fixtures070 import files
from test_gui_browser070 import api
assert sys.platform=='win32' and os.environ.get('BOB_NATIVE_REVIEW077')=='1'
CHILD=r"""
import sys,os,threading,json
from pathlib import Path
from fixtures070 import state
import gui,snapshot_windows070
from idle_release065 import IdleHTTPServer
assert sys.platform=='win32' and os.environ.get('BOB_NATIVE_REVIEW077')=='1'
root=Path(sys.argv[1]);work=root.parent;st,mem=state(root,Path(sys.argv[2]))
assert not hasattr(st,'_pilot070_host_key_provider')
def local_only(event,args):
 if event in ('socket.connect','socket.bind'):
  address=args[1]
  if not isinstance(address,tuple) or address[0] not in ('127.0.0.1','::1'):raise AssertionError('external socket forbidden')
 if event in ('socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr') and args[0] not in ('127.0.0.1','::1','localhost'):raise AssertionError('external DNS forbidden')
sys.addaudithook(local_only)

actual=snapshot_windows070.permitted
def observe(root,rel,*a,**kw):
 with (work/'trace.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(rel)+'\n')
 return actual(root,rel,*a,**kw)
snapshot_windows070.permitted=observe
# Exactly the same installed GUI handler/server; shutdown only via owned stdin.
with IdleHTTPServer(('127.0.0.1',0),gui.Handler) as server:
 server.state=st
 print(f'http://127.0.0.1:{server.server_port}/#{st.token}',flush=True)
 def owned_shutdown():
  if sys.stdin.readline().strip()=='STOP':server.shutdown()
 threading.Thread(target=owned_shutdown,daemon=True).start()
 try:server.serve_forever()
 finally:mem.db.close()
print('PASS owned Bob graceful server exit',flush=True)
"""
ACTIVE='local_goal_pilot_active070_HOLD'
Q='Sprawdź poprawność plików Fotka.png i Zapis.csv.'
RULE='Dzwiek.wav ma dokładnie 8000 Hz i Zapis.csv ma dokładnie 2 rekordy'
def rows(db):
 with closing(sqlite3.connect(db)) as c:
  return list(c.execute('SELECT id,role,content FROM chat_messages ORDER BY id')),dict(c.execute("SELECT name,value FROM chat_options WHERE name=? OR name GLOB 'local_goal_pilot070_*'",(ACTIVE,)))
def captures(work):
 p=work/'trace.jsonl';return list(map(json.loads,p.read_text().splitlines())) if p.exists() else []
def envelope(private):
 with closing(sqlite3.connect(private)) as c:
  phase,data=c.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone();assert phase=='enabled' and len(data)>32;return hashlib.sha256(data).hexdigest()
def server(root,db,app,baseline=False):
 # Preserve runner/browser parent environment. Only owned Bob child sees
 # synthetic profile roots; DPAPI still uses the real logged-in QA account.
 app=app.resolve(strict=True);home=app/'home';roaming=app/'roaming'
 home.mkdir(exist_ok=True);roaming.mkdir(exist_ok=True)
 env={**os.environ,'HOME':str(home),'USERPROFILE':str(home),'LOCALAPPDATA':str(app),'APPDATA':str(roaming)}
 env.pop('BOB_METHOD_QA_LINUX',None)
 if baseline:
  old=Path(os.environ['BOB_REVIEW_BASE']).resolve(strict=True)
  env['PYTHONPATH']=os.pathsep.join((str(old/'bob-python'),str(old/'qa-work')))

 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 # Actual startup must print the private loopback endpoint. Never emit it in proof.
 result=queue.Queue();threading.Thread(target=lambda:result.put(p.stdout.readline()),daemon=True).start()
 try:url=result.get(timeout=20).decode().strip();assert url.startswith('http://127.0.0.1:') and '#' in url
 except BaseException:
  p.terminate();p.wait(timeout=10);p.stdin.close();p.stdout.close();p.stderr.close();raise
 return p,url
def stop(p):
 assert p.poll() is None
 p.stdin.write(b'STOP\n');p.stdin.flush()
 try:out,err=p.communicate(timeout=20)
 except subprocess.TimeoutExpired:
  p.terminate();p.communicate(timeout=10);raise
 assert p.returncode==0 and b'PASS owned Bob graceful server exit' in out and not err
def page_for(browser,url):
 p=browser.new_page();errs=[];p.on('pageerror',lambda e:errs.append(str(e)));p.on('dialog',lambda d:d.accept())
 p.goto(url);p.locator('#pilot070-read summary').click();return p,errs
def pending(page,kind):
 if kind=='health':
  page.locator('#pilot070-goal').fill(Q);page.locator('#pilot074-health').click()
 else:
  page.locator('#pilot071-current').check();page.locator('#pilot070-rules').fill(RULE);page.locator('#pilot070-prepare').click()
 page.locator('#pilot070-select').wait_for();expect(page.locator('#pilot070-status')).to_contain_text('Jeszcze niczego')
def reopen(page):
 page.locator('#pilot077-review').wait_for();page.locator('#pilot077-review').click();page.locator('#pilot070-select').wait_for()
 expect(page.locator('#pilot070-status')).to_contain_text('Niczego jeszcze nie odczytałem')
def signed_review(db):
 hist,opt=rows(db);a=json.loads(opt[ACTIVE]);assert a['payload']['phase']=='review' and len(a['mac'])==64
 assert 'local_goal_pilot070_'+a['payload']['session'] not in opt
 return hist,opt
def main():
 assert version('playwright')=='1.62.0'
 scratch=Path(os.environ['BOB_REVIEW_SCRATCH']).resolve(strict=True)
 assert scratch.name=='bob-review-live-compat077-'+os.environ['GITHUB_RUN_ID'] and scratch.parent==Path(os.environ['RUNNER_TEMP']).resolve(strict=True)
 # No override to HOME/USERPROFILE/LOCALAPPDATA/APPDATA in parent. Fail closed
 # if any belongs to our owned synthetic fixture root.
 for key in ('HOME','USERPROFILE','LOCALAPPDATA','APPDATA'):
  v=os.environ.get(key)
  if v:assert not Path(v).resolve().is_relative_to(scratch)
 with tempfile.TemporaryDirectory(dir=scratch,prefix='native-review-') as td,sync_playwright() as pw:
  work=Path(td).resolve(strict=True);root=work/'project';root.mkdir();app=work/'app';app.mkdir();db=work/'fixture.sqlite';private=app/'LocalAgentAI'/'private-agent070'/'read-pilot.sqlite'
  f=files();orig={'Fotka.png':f['Logo.png'],'Dzwiek.wav':f['Mono.wav'],'Zapis.csv':f['Tabela.csv']}
  for n,b in orig.items():(root/n).write_bytes(b)
  # Standard, pinned Playwright-bundled Chromium; explicit fresh local
  # browser profile, no flags, alternative binary or policy bypass.
  profile=work/'browser-profile';assert not profile.exists()
  browser=pw.chromium.launch_persistent_context(str(profile),headless=True)
  assert profile.is_dir()
  print('PASS pinned Playwright 1.62.0 standard Chromium with fresh owned profile and normal runner parent environment',flush=True)
  p,url=server(root,db,app)
  try:
   assert api(url,'pilot077_review_recover',{'confirmation':True},False)[0]==403 and not private.exists()
   page,errors=page_for(browser,url);page.locator('#pilot070-enable').click();page.locator('#pilot070-controls').wait_for()
   digest=envelope(private)
   for kind,expected in [('health',['Fotka.png','Fotka.png','Zapis.csv','Zapis.csv']),('criteria',['Dzwiek.wav','Dzwiek.wav','Zapis.csv','Zapis.csv'])]:
    before=rows(db)[0];count=len(captures(work));pending(page,kind);h,o=signed_review(db)
    assert h[:-1]==before and captures(work)[count:]==[] and not errors
    assert api(url,'pilot077_review_recover',{'confirmation':False})[0]==400
    page.close();stop(p);p,url=server(root,db,app);assert envelope(private)==digest
    page,errors=page_for(browser,url);expect(page.locator('#pilot077-review')).to_be_visible()
    assert rows(db)==(h,o) and captures(work)[count:]==[]
    reopen(page);assert rows(db)==(h,o) and captures(work)[count:]==[]
    page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany',timeout=20000)
    assert rows(db)[0][:-1]==h and captures(work)[count:]==expected and not errors
    page.locator('#pilot070-resume').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany')
    assert len(rows(db)[0])==len(h)+1 and captures(work)[count:]==expected
    print('PASS native DPAPI/Chromium',kind,'restart explicit review and approval, zero reads before, exact captures and immutable replay',flush=True)
   # Preserve the old live path contract: same identity, in-place content
   # update between preview and actual approval must be read freshly.
   pending(page,'criteria');h,o=signed_review(db);count=len(captures(work))
   target=root/'Zapis.csv';oldstat=target.stat()
   target.write_bytes(b'Nazwa,Cena\nA,1\nB,2\nC,3\n')
   newstat=target.stat();assert (newstat.st_dev,newstat.st_ino)==(oldstat.st_dev,oldstat.st_ino) and newstat.st_size!=oldstat.st_size
   assert captures(work)[count:]==[] and rows(db)==(h,o)
   page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany',timeout=20000)
   expect(page.locator('#chat-history')).to_contain_text('rekordy danych 3')
   expect(page.locator('#chat-history')).to_contain_text('Warunki: 1 spełnionych, 1 niespełnionych.')
   assert rows(db)[0][:-1]==h and captures(work)[count:]==['Dzwiek.wav','Dzwiek.wav','Zapis.csv','Zapis.csv'] and not errors
   target.write_bytes(orig['Zapis.csv'])
   # Same name and identical bytes, but a replaced inode is not the selected
   # source identity. Hold before captures and preserve exact unapproved row.
   pending(page,'criteria');h,o=signed_review(db);count=len(captures(work));oldstat=target.stat()
   tmp=root/'new-source.csv';tmp.write_bytes(orig['Zapis.csv']);tmp.replace(target)
   newstat=target.stat();assert (newstat.st_dev,newstat.st_ino)!=(oldstat.st_dev,oldstat.st_ino)
   page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_contain_text('review source changed',timeout=20000)
   assert rows(db)==(h,o) and captures(work)[count:]==[] and not errors
   assert api(url,'pilot070_read_discard',{'confirmation':True})[0]==200
   page.close();page,errors=page_for(browser,url)
   print('PASS native live same-inode changed bytes freshly captured, 3 current records and changed criterion; equal-byte replaced inode held zero reads',flush=True)
   # Explicit discard recovered review, ordinary new turn and source mutation.
   page.locator('#pilot071-current').uncheck();pending(page,'health');count=len(captures(work));page.locator('#pilot070-discard').click();expect(page.locator('#pilot070-status')).to_contain_text('Plan odrzucony')
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and len(captures(work))==count
   pending(page,'health');page.close();stop(p);p,url=server(root,db,app);page,errors=page_for(browser,url)
   (root/'Fotka.png').write_bytes(b'changed test file')
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and len(captures(work))==count
   (root/'Fotka.png').write_bytes(orig['Fotka.png'])
   # Scope supersession by same-history peer public preview, never use network.
   pending(page,'health')
   assert api(url,'pilot070_read_progress',{})[1]['status']=='review_available'
   # Native public key facility is a separate private host; no network action selected.
   # Actual peer preview belongs to same process; must block old local review.
   assert api(url,'pilot070_public_enable',{'confirmation':True})[0]==200
   c,peer=api(url,'pilot070_public_prepare',{'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'Porównanie testowe','phrase':'test value','measure_before':'','measure_unit':'','measure_after':''})
   assert c==200 and peer['network_started'] is False
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and len(captures(work))==count
   assert api(url,'pilot070_public_discard',{'token':peer['token'],'confirmation':True})[0]==200
   assert api(url,'pilot070_read_discard',{'confirmation':True})[0]==200
   assert envelope(private)==digest and {f.name:f.read_bytes() for f in root.iterdir()}==orig
   print('PASS explicit discard, stale modified source and peer preview hold; real DPAPI envelope unchanged',flush=True)
   page.close();page,errors=page_for(browser,url);pending(page,'health');h,o=signed_review(db);page.close();stop(p)
   # Foreign selected folder has same filenames/bytes, no authority to recover.
   other=work/'foreign';other.mkdir()
   for n,b in orig.items():(other/n).write_bytes(b)
   p,url=server(other,db,app)
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and rows(db)==(h,o) and len(captures(work))==count
   stop(p);p,url=server(root,db,app);assert envelope(private)==digest
   # Real wall-clock expiry, not a forged timestamp or model.
   deadline=json.loads(o[ACTIVE])['payload']['review_expires077']
   end=time.monotonic()+125
   while int(time.time())<=deadline and time.monotonic()<end:time.sleep(min(2,max(.01,deadline-int(time.time())+1)))
   assert int(time.time())>deadline
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and len(captures(work))==count
   assert api(url,'pilot070_read_discard',{'confirmation':True})[0]==200
   page,errors=page_for(browser,url);pending(page,'health');h,o=signed_review(db);page.close();stop(p)
   # Actual released source with SAME native DPAPI store, no key injection.
   p,url=server(root,db,app,baseline=True)
   assert api(url,'pilot070_read_progress',{})[0]==400 and len(captures(work))==count
   assert api(url,'pilot070_read_discard',{'confirmation':True})[0]==200
   stop(p);p,url=server(root,db,app)
   assert api(url,'pilot077_review_recover',{'confirmation':True})[0]==400 and rows(db)[0]==h and len(captures(work))==count
   assert envelope(private)==digest and not errors
   print('PASS foreign owner, real expiry, exact released downgrade/discard/new reader with same DPAPI envelope and no duplicate history',flush=True)
  finally:
   if p.poll() is None:stop(p)
   browser.close()
 assert not work.exists()
 print('PASS owned synthetic root removed',flush=True)
if __name__=='__main__':main()
