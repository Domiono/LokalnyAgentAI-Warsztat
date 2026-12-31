"""Actual desktop UI, verified heterogeneous recipe, fresh values and restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from goal_recheck_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES,verify
from goal_workflow_shape068 import verified_shape
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite'
 for n,b in FILES.items():(d/n).write_bytes(b)
 def record(key):
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute('SELECT value FROM chat_options WHERE name=?',(key,)).fetchone();return row[0] if row else None
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18108','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return child,page
 def close(child,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');child.communicate(timeout=20);assert child.returncode==0;page.close()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);child,page=start(browser);expect.set_options(timeout=60000)
  try:
   proof={}
   for i,(q,e) in enumerate(STEPS):
    if i==1:(d/'Logo.png').write_bytes(HASH_BYTES);(d/'Ustawienia.json').write_bytes(MUTATION)
    if i==3:(d/'ModelA.glb').write_bytes(b'invalid')
    if i==4:(d/'ModelA.glb').write_bytes(FILES['ModelA.glb'])
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();a=last.inner_text();verify(i,a,record('local_goal_checkpoint068'),record('goal_flow_scope068'),proof)
    page.screenshot(path=str(ROOT/f'goalrecheck069-{i}.png'));print('PASS native Windows goal recheck',i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}=={**FILES,'Logo.png':HASH_BYTES,'Ustawienia.json':MUTATION};close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
