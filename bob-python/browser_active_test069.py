"""Actual Windows UI: two verified clarification cycles; equivalent bucket held."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from active_test_fixture069 import FILES,STEPS,SRC,EXPECTED
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};memory=d/'memory.sqlite'
 for n,b in FILES.items():(d/n).write_bytes(b)
 def saved():
  with closing(sqlite3.connect(memory)) as db:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='saved_math_cases059'").fetchone()[0])
 child=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18110','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=child.stdout.readline().strip().split('adres: ',1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   for i,(q,e) in enumerate(STEPS):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);expect(page.locator('#chat-history .bubble').last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'activetest069-{i}.png'))
    assert (d/'f.py').read_bytes()==(SRC if i<=3 else EXPECTED) and (d/'g.py').read_bytes()==FILES['g.py']
    counts=sorted(len(row[1]) for row in saved().values());assert counts==([3] if i<=1 else [4] if i==2 else [5] if i==3 else [3,5] if i<=5 else [4,5])
    if i==3:
     page.get_by_role('button',name='Zapisz poprawkę',exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text('Zapisano f.py');assert (d/'f.py').read_bytes()==EXPECTED
    print('PASS Windows actual active test',i,e,flush=True)
   assert page.get_by_role('button',name='Zapisz poprawkę',exact=True).count()==0 or not page.get_by_role('button',name='Zapisz poprawkę',exact=True).is_visible()
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');child.communicate(timeout=20);assert child.returncode==0;browser.close()
 finally:
  if child.poll() is None:child.terminate();child.wait(timeout=10)
