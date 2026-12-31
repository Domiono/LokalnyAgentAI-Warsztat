"""Actual desktop paired workflow, full evidence/resume and synthetic source preservation."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from paired_goal_fixture068 import FILES,STEPS
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite'
 for n,b in FILES.items():(d/n).write_bytes(b)
 def start(browser):
  p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18107','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=p.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return p,page
 def close(p,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;page.close()
 def stored():
  with closing(sqlite3.connect(memory)) as db:return {n:json.loads(v) for n,v in db.execute("SELECT name,value FROM chat_options WHERE name IN ('local_goal_checkpoint068','goal_flow_scope068')")}
 def checkpoint():return stored()['local_goal_checkpoint068']
 def send(page,q,e,i):
  before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
  last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'pairedgoal068-{i}.png'));return last.inner_text()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);expect.set_options(timeout=60000);p,page=start(browser)
  try:
   for i,(q,e) in enumerate(STEPS):
    if i==4:(d/'Brak.wav').write_bytes(b'bad')
    if i==5:
     (d/'Brak.wav').write_bytes(FILES['Dzwiek2.wav']);close(p,page);p,page=start(browser)
    a=send(page,q,e,i)
    if i==0:assert stored()=={} and 'PNG:' not in a and 'WAV PCM' not in a
    if i==1:
     assert all(x in a for x in ('CSV: separator','GLB 2.0:','WAV PCM 16-bit:')) and 'GLB: potwierdzone wymiary' not in a;done=stored();assert checkpoint()['phase']=='done' and checkpoint()['next']==3
    if i in (2,3):assert stored()==done and 'PNG:' not in a and 'Powtórzone klucze' not in a
    if i==4:assert checkpoint()['phase']=='blocked' and checkpoint()['next']==1;prefix=checkpoint()['reports'][0]
    if i==5:assert checkpoint()['phase']=='done' and checkpoint()['next']==2 and checkpoint()['reports'][0]==prefix;replayed=stored()
    if i==6:assert stored()==replayed
    if i==7:assert stored()=={}
    if i==8:shared=stored()
    if i in (9,10):assert stored()==shared and "PNG:" not in a and "SHA-256 (" not in a
    print('PASS native Windows paired goal',i,e,flush=True)
   assert all((d/n).read_bytes()==b for n,b in FILES.items()) and (d/'Brak.wav').read_bytes()==FILES['Dzwiek2.wav'];close(p,page)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
