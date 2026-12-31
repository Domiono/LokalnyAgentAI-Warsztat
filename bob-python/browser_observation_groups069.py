"""Actual desktop grouped read-only goals, exact evidence, restart and scope."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from observation_groups_fixture069 import FILES,UI_STEPS
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite';project=d/'project';project.mkdir()
 for n,b in FILES.items():(project/n).write_bytes(b)
 def start(browser):
  p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18107','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=p.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return p,page
 def close(p,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;page.close()
 def stored():
  with closing(sqlite3.connect(memory)) as db:
   with closing(db.execute("SELECT name,value FROM chat_options WHERE name IN ('local_goal_checkpoint068','goal_flow_scope068')")) as c:return {n:json.loads(v) for n,v in c}
 def checkpoint():return stored()['local_goal_checkpoint068']
 def send(page,q,e,i):
  hist=page.locator('#chat-history .bubble');before=hist.count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(hist).to_have_count(before+2)
  last=hist.last;expect(last).to_contain_text(e);expect(hist.nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'grouped069-{i}.png'));return last.inner_text()
 digest=hashlib.sha256(FILES['Baner.png']).hexdigest()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);expect.set_options(timeout=60000);p,page=start(browser)
  try:
   for i,(q,e) in enumerate(UI_STEPS):
    if i==5:(project/'Brak.wav').write_bytes(b'bad')
    if i==6:
     (project/'Brak.wav').write_bytes(FILES['Nagranie.wav']);close(p,page);p,page=start(browser)
    a=send(page,q,e,i)
    if i==0:assert stored()=={} and 'PNG:' not in a and 'SHA-256 (' not in a
    if i in (1,2):
     assert all(x in a for x in ('1. Baner.png','2. Baner.png','3. Nagranie.wav','PNG: 320 × 200',digest,'WAV PCM 16-bit:'))
     done=stored();cp=checkpoint();assert cp['phase']=='done' and cp['next']==3
     assert digest in cp['reports'][1]['result']['message']
    if i in (3,4):assert stored()==done and 'PNG:' not in a and 'SHA-256 (' not in a
    if i==5:assert checkpoint()['phase']=='blocked' and checkpoint()['next']==2;prefix=checkpoint()['reports'][:2]
    if i==6:assert checkpoint()['phase']=='done' and checkpoint()['next']==3 and checkpoint()['reports'][:2]==prefix;replayed=stored()
    if i in (7,8):assert stored()==replayed
    if i==9:assert checkpoint()['phase']=='done' and checkpoint()['next']==2 and digest in a and '1. Baner.png' in a and '2. Baner.png' in a;single=stored()
    if i==10:assert stored()==single and 'PNG:' not in a and 'WAV PCM' not in a
   assert all((project/n).read_bytes()==b for n,b in FILES.items()) and (project/'Brak.wav').read_bytes()==FILES['Nagranie.wav'];close(p,page)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
print('PASS actual Windows shared artifact observation groups, exact provenance and resume without previous reads.')
