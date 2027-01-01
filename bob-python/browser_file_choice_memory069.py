"""Actual Windows native UI with duplicate filenames, verified metadata and restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from file_choice_memory_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite'
 for n,b in FILES.items():(d/n).parent.mkdir(exist_ok=True);(d/n).write_bytes(b)
 def raw():
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute("SELECT value FROM chat_options WHERE name='file_choice_memory069'").fetchone();return row[0] if row else None
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18146','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return child,page
 def close(child,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');child.communicate(timeout=20);assert child.returncode==0;page.close()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);child,page=start(browser);expect.set_options(timeout=60000)
  try:
   proof={}
   for i,(q,e) in enumerate(STEPS):
    if i==3:
     close(child,page);child,page=start(browser)
     # Startup history loads asynchronously. Confirm the exact three
     # persisted pairs and learned selection before sending another turn.
     prior=page.locator('#chat-history .bubble')
     expect(prior).to_have_count(2*i)
     for j,(old_q,old_e) in enumerate(STEPS[:i]):
      expect(prior.nth(2*j)).to_have_text(old_q)
      expect(prior.nth(2*j+1)).to_contain_text(old_e)
     assert raw()==proof['raw']
    if i==6:(d/'c').mkdir();(d/'c/settings.json').write_bytes(b'{}')
    expect(page.locator('#chat-history .bubble')).to_have_count(2*i)
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);expect(page.locator('#chat-input')).to_have_value(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled()
    verify(i,last.inner_text(),raw(),proof);page.screenshot(path=str(ROOT/f'filechoice069-{i}.png'))
    print('PASS native Windows file-choice memory',i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}==FILES;close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
