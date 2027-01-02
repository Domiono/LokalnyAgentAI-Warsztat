"""Actual Windows Chromium/DPAPI test. No Linux fallback, no key injection."""
import sys,os,time,json,sqlite3,tempfile,subprocess,hashlib
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from fixtures070 import files
from test_native_methods_windows070 import png,wav
from test_gui_browser070 import api,stop
from goal_contract068 import digest
assert sys.platform=='win32' and os.getenv('BOB_NATIVE_HEALTH_QA')=='1'
CHILD=r'''
import sys,os,json,time
from pathlib import Path
assert sys.platform=='win32' and os.environ.get('BOB_NATIVE_HEALTH_QA')=='1'
from fixtures070 import state
import gui,snapshot_windows070,read_pilot070
root=Path(sys.argv[1]);work=root.parent;st,mem=state(root,Path(sys.argv[2]))
def record(event,path=""):
 with (work/'trace.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps([event,path])+'\n')
def barrier(action,path):
 flag=work/'barrier.txt'
 if not flag.exists() or flag.read_text()!=action+':'+path:return
 record('barrier',action+':'+path)
 until=time.monotonic()+10
 while flag.exists() and time.monotonic()<until:time.sleep(.04)
 if flag.exists():raise ValueError('QA barrier timeout')
actual=snapshot_windows070.permitted
def observe(root,rel,*a,**kw):
 record('open',rel);v=actual(root,rel,*a,**kw);record('capture',rel);barrier('capture',rel);return v
snapshot_windows070.permitted=observe
oldrun=read_pilot070.ReadPilot._run
def run(self,row,p,reg,resume,progress,cancelled):
 if row.get('binding_mode')=='exact_health074':barrier('run','owner')
 return oldrun(self,row,p,reg,resume,progress,cancelled)
read_pilot070.ReadPilot._run=run
oldpub=read_pilot070.ReadPilot._publish
def publish(self,row,r,v):
 if row.get('binding_mode')=='exact_health074':barrier('publish','owner')
 return oldpub(self,row,r,v)
read_pilot070.ReadPilot._publish=publish
# Deliberately no synthetic key provider: actual ReadPilotKeys opens current-user DPAPI.
gui.serve(st,no_browser=True)
'''
def server(root,db,app):
 env={**os.environ,'LOCALAPPDATA':str(app.resolve(strict=True))}
 env.pop('BOB_METHOD_QA_LINUX',None)
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:');return p,url
def records(work,event):
 f=work/'trace.jsonl';return [p for k,p in map(json.loads,f.read_text().splitlines()) if k==event] if f.exists() else []
def barrier(work,value):
 for _ in range(80):
  if value in records(work,'barrier'):return
  time.sleep(.1)
 raise AssertionError('bounded barrier not observed '+value)
def flag(work,value):(work/'barrier.txt').write_text(value)
def unflag(work):(work/'barrier.txt').unlink()
def db_state(db):
 with closing(sqlite3.connect(db)) as con:
  opts=dict(con.execute('SELECT name,value FROM chat_options WHERE name=? OR name GLOB ?',(ACTIVE,'local_goal_pilot070_*')))
  hist=list(con.execute('SELECT id,role,content FROM chat_messages ORDER BY id'));anchor=list(con.execute('SELECT * FROM chat_anchors ORDER BY 1'))
 return opts,hist,anchor
def signed(db):
 opts,h,anchors=db_state(db);a=json.loads(opts[ACTIVE]);key='local_goal_pilot070_'+a['payload']['session'];r=json.loads(opts[key]);assert set(a)==set(r)=={'format','payload','mac'} and len(a['mac'])==len(r['mac'])==64
 return a['payload'],r['payload'],h,anchors
def envelope(db):
 with closing(sqlite3.connect(db)) as con:
  row=con.execute('SELECT phase,envelope FROM key_state WHERE id=1').fetchone();assert row[0]=='enabled' and isinstance(row[1],bytes) and len(row[1])>32
  return hashlib.sha256(row[1]).hexdigest()
def open_page(browser,url):
 p=browser.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept());p.goto(url);p.locator('#pilot070-read summary').click();return p,errors
def preview(page):
 page.locator('#pilot070-goal').fill(Q);page.locator('#pilot074-health').click();page.locator('#pilot070-select').wait_for();expect(page.locator('#pilot070-preview')).to_contain_text('Logo.png')
def pending(page):
 expect(page.locator('#pilot074-pending')).to_be_visible(timeout=20000);expect(page.locator('#pilot070-status')).to_contain_text('Jeszcze nie zapisano');expect(page.locator('#pilot074-partial')).to_contain_text('historyczne')
def review(page,action):
 if action=='retry':page.locator('#pilot074-failed').select_option('s1')
 page.locator('#pilot074-'+action).click();page.locator('#pilot074-confirm').wait_for()
def start_pending(page,db,work):
 opts,h,a=db_state(db);count=len(records(work,'open'));preview(page)
 assert len(records(work,'open'))==count
 page.locator('#pilot070-select').click();pending(page)
 scope,r,h2,a2=signed(db);assert scope['binding_mode']=='exact_health074' and 'health_final_sha074' not in scope and a2==a and h2[:-1]==h and h2[-1][1:] == ('user',Q)
 assert [z['status'] for z in r['steps']].count('verified')==2
 assert records(work,'open')[count:]==['Logo.png','Mono.wav','Mono.wav','Tabela.csv','Tabela.csv']
 return scope,r,h2,a2
ACTIVE='local_goal_pilot_active070_HOLD';Q='Sprawdź poprawność plików Logo.png, Mono.wav i Tabela.csv.'
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 work=Path(td).resolve(strict=True);root=work/'project';root.mkdir();app=work/'app';app.mkdir();db=work/'chat.sqlite';private=app/'LocalAgentAI'/'private-agent070'/'read-pilot.sqlite'
 expected=files();expected['Logo.png']=b'bad PNG'
 for n,b in expected.items():(root/n).write_bytes(b)
 browser=pw.chromium.launch(headless=True)
 proc,url=server(root,db,app)
 try:
  assert api(url,'pilot070_read_status',{},False)[0]==403 and not private.exists()
  page,errors=open_page(browser,url);expect(page.locator('#pilot070-enable')).to_be_visible()
  page.locator('#pilot070-enable').click();page.locator('#pilot070-controls').wait_for()
  key_digest=envelope(private);before=db_state(db);preview(page);assert len(records(work,'open'))==0 and not before[2];page.locator('#pilot070-discard').click()
  # Discarded pre-review user row is allowed in old host, no final receipt.
  scope,r,h,anchors=start_pending(page,db,work);assert not errors;count=len(records(work,'open'))
  page.close()
 finally:stop(proc)
 proc,url=server(root,db,app)
 try:
  page,errors=open_page(browser,url);pending(page);assert envelope(private)==key_digest and signed(db)==(scope,r,h,anchors) and len(records(work,'open'))==count
  expected['Logo.png']=png(37,19);(root/'Logo.png').write_bytes(expected['Logo.png']);expected['Mono.wav']=wav(22050,1);(root/'Mono.wav').write_bytes(expected['Mono.wav'])
  review(page,'retry');flag(work,'run:owner');page.locator('#pilot074-confirm').click();barrier(work,'run:owner')
  ar,rr,hr,aa=signed(db);assert rr['phase']=='paused' and rr['steps'][0]['status']=='ready' and rr['steps'][1:]==r['steps'][1:] and hr==h and aa==anchors and len(records(work,'open'))==count
  page.close()
 finally:stop(proc)
 unflag(work);proc,url=server(root,db,app)
 try:
  page,errors=open_page(browser,url);flag(work,'publish:owner');page.locator('#pilot070-resume').click();barrier(work,'publish:owner')
  ar,rr,hr,aa=signed(db);assert rr['phase']=='done' and all(x['status']=='verified' for x in rr['steps']) and 'health_final_sha074' not in ar and hr==h and aa==anchors
  assert records(work,'open')[count:]==['Logo.png','Logo.png'] and rr['steps'][1:]==r['steps'][1:]
  page.close()
 finally:stop(proc)
 unflag(work);proc,url=server(root,db,app)
 try:
  page,errors=open_page(browser,url);page.locator('#pilot070-resume').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany',timeout=20000)
  af,rf,hf,aa=signed(db);assert af['health_final_sha074']==digest(rf) and rf==rr and hf[:-1]==h and len(aa)==len(anchors)+1 and '8000 Hz' in hf[-1][2] and 'historyczne' in hf[-1][2] and envelope(private)==key_digest
  page.locator('#pilot070-resume').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany');assert signed(db)==(af,rf,hf,aa) and len(records(work,'open'))==count+2
  print('PASS actual Windows DPAPI/Chromium pending review, process death before dispatch/final, failed-only capture and immutable replay',flush=True)
  # Existing frame cannot promote a health receipt; old compare remains usable.
  page.locator('#turn070-panel summary').click();page.locator('#turn070-enable').click();expect(page.locator('#turn070-disable')).to_be_visible()
  page.locator('#chat-input').fill('Co z tego wynika?');page.locator('#chat-send').click();panel=page.locator('#turn070-choice');expect(panel).to_contain_text('Nie mam potwierdzonego wyniku do kontynuacji')
  panel.get_by_role('button',name='Anuluj').click();assert signed(db)==(af,rf,hf,aa)
  prior=len(records(work,'open'));page.locator('#pilot071-current').check();page.locator('#pilot070-rules').fill('Logo.png ma dokładnie 37 x 19 pikseli');page.locator('#pilot070-prepare').click();page.locator('#pilot070-select').wait_for()
  page.locator('#pilot070-select').click();expect(page.locator('#chat-history')).to_contain_text('Warunki: 1 spełnionych, 0 niespełnionych.',timeout=20000)
  al,rl,hl,aal=signed(db);assert al['binding_mode']=='fresh_criteria071' and 'health_final_sha074' not in al and records(work,'open')[prior:]==['Logo.png','Logo.png']
  page.locator('#chat-input').fill('Co z tego wynika?');page.locator('#chat-send').click();expect(panel).to_contain_text('Nowe zadanie czy poprzedni potwierdzony wynik?')
  panel.get_by_role('button',name='Pokaż poprzedni potwierdzony wynik').click();expect(panel).to_contain_text('nie sprawdzałem go ponownie');assert signed(db)==(al,rl,hl,aal)
  page.locator('#pilot071-current').uncheck()
  print('PASS actual Windows health old-frame unbound, prior comparison and historical frame unchanged',flush=True)
  # Separate partial acceptance/discard with no extra reads.
  expected['Logo.png']=b'bad again';(root/'Logo.png').write_bytes(expected['Logo.png'])
  a,r,h,aa=start_pending(page,db,work);n=len(records(work,'open'));review(page,'accept');page.locator('#pilot074-confirm').click();expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany')
  ap,rp,hp,aprev=signed(db);assert rp==r and hp[:-1]==h and len(records(work,'open'))==n and ap['health_final_sha074']==digest(r)
  a,r,h,aa=start_pending(page,db,work);n=len(records(work,'open'));review(page,'discard');page.locator('#pilot074-confirm').click();expect(page.locator('#pilot070-status')).to_contain_text('Plan odrzucony')
  opts,hd,ad=db_state(db);assert json.loads(opts[ACTIVE])['payload']['phase']=='revoked' and hd==h and ad==aa and len(records(work,'open'))==n
  # Real root replacement after exact reviewed retry; existing native root identity must hold before captures.
  a,r,h,aa=start_pending(page,db,work);n=len(records(work,'open'));review(page,'retry')
  displaced=root.with_name('project-displaced');root.rename(displaced);root.mkdir()
  for name,data in expected.items():(root/name).write_bytes(data)
  page.locator('#pilot074-confirm').click();expect(page.locator('#pilot070-status')).to_contain_text('health identity',timeout=10000)
  page.locator('#pilot070-stop').wait_for(state='hidden')
  assert len(records(work,'open'))==n
  for x in root.iterdir():x.unlink()
  root.rmdir();displaced.rename(root)
  # Actual stable selected root but changed captured bytes between two native opens; stop before WAV.
  expected['Logo.png']=png(18,23);(root/'Logo.png').write_bytes(expected['Logo.png']);preview(page);flag(work,'capture:Logo.png');n=len(records(work,'open'));page.locator('#pilot070-select').click();barrier(work,'capture:Logo.png');expected['Logo.png']=png(51,29);(root/'Logo.png').write_bytes(expected['Logo.png']);unflag(work)
  expect(page.locator('#pilot070-status')).to_contain_text('Wstrzymano',timeout=20000);assert records(work,'open')[n:]==['Logo.png','Logo.png']
  page.locator('#tools-toggle').click();page.locator('#chat-clear').click();expect(page.locator('#chat-history .bubble')).to_have_count(0);page.locator('#tools-toggle').click()
  # Windows existing clear revokes but keeps protected run row, disable removes both.
  opts,h,a=db_state(db);assert h==[] and a==[] and json.loads(opts[ACTIVE])['payload']['phase']=='revoked'
  if not page.locator('#pilot070-read').evaluate('(e)=>e.open'):page.locator('#pilot070-read summary').click()
  page.locator('#pilot070-disable').click();expect(page.locator('#pilot070-enable')).to_be_visible();assert db_state(db)[0]=={} and envelope(private)==key_digest
  assert not errors;page.close()
  assert {x.name:x.read_bytes() for x in root.iterdir()}==expected
  print('PASS actual Windows exact partial/discard, root rebind/digest fatal, clear revoke and disable erase, source bytes preserved',flush=True)
 finally:stop(proc);browser.close()
print('PASS actual Windows protected pending health lifecycle; no physical phone claim')
