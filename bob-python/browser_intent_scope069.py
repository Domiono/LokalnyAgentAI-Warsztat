"""Actual desktop UI, verified heterogeneous recipe, fresh values and restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from intent_scope_fixture069 import FILES,STEPS,CHANGED,verify
from goal_workflow_shape068 import verified_shape
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite'
 for n,b in FILES.items():(d/n).write_bytes(b)
 def record(key):
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute('SELECT value FROM chat_options WHERE name=?',(key,)).fetchone();return row[0] if row else None
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18115','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return child,page
 def close(child,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');child.communicate(timeout=20);assert child.returncode==0;page.close()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);child,page=start(browser);expect.set_options(timeout=60000)
  try:
   proof={}
   for i,(q,e) in enumerate(STEPS):
    if i==4:(d/'Trzecie.csv').write_bytes(CHANGED)
    if i==10:(d/'A.csv').write_bytes(b'Nazwa;Cena\nA;1\n')
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);expect(page.locator('#chat-input')).to_have_value(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text('Poprawka intencji projektu' if q.startswith('Zapamietaj ten odczyt jako:') else q);expect(page.locator('#chat-send')).to_be_enabled();a=last.inner_text();verify(i,a,record('intent_corrections066'),proof)
    if q.startswith('Zapamietaj ten odczyt jako:'):
     with closing(sqlite3.connect(memory)) as db:
      assert db.execute("SELECT COUNT(*) FROM chat_messages WHERE content=?",(q,)).fetchone()[0]==0
     assert q not in page.locator('#chat-history').inner_text()
    page.screenshot(path=str(ROOT/f'intentscope069-{i}.png'));print('PASS native Windows intent scope',i,e,flush=True)
   assert (d/'A.csv').read_bytes()==b'Nazwa;Cena\nA;1\n'
   assert {n:(d/n).read_bytes() for n in FILES}=={**FILES,'Trzecie.csv':CHANGED};close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
