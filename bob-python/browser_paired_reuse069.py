"""Actual desktop UI, verified heterogeneous recipe, fresh values and restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from paired_reuse_fixture069 import FILES,STEPS,MUTATION,HASH_BYTES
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
   for i,(q,e) in enumerate(STEPS):
    if i==2:close(child,page);child,page=start(browser)
    if i==4:(d/'Nowa.png').write_bytes(HASH_BYTES);(d/'Inne.json').write_bytes(MUTATION)
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();a=last.inner_text();raw=record('goal_workflow_shape068');cur=record('local_goal_checkpoint068')
    if i==0:assert raw is None and 'SHA-256 (' in a and 'GLB: potwierdzone wymiary' in a;cp=cur
    if i==1:
     learned=raw;row=json.loads(raw)['rows'][0];assert row['mode']=='paired' and row['steps']==[[0,'hash'],[1,'json'],[2,'glb']] and verified_shape(row) and 'Logo.png' not in raw and 'ModelA.glb' not in raw and hashlib.sha256(FILES['Logo.png']).hexdigest() not in raw
    if i in (1,2,3):assert cur==cp and raw==learned
    if i==3:assert all(x in a for x in ('sumę SHA-256','powtarzające się klucze JSON','wymiary lokalnych siatek GLB','Niczego jeszcze nie odczytałem')) and 'SHA-256 (' not in a
    if i==4:assert hashlib.sha256(HASH_BYTES).hexdigest() in a and 'Powtórzone klucze w tych samych obiektach JSON: 3' in a and 'GLB: potwierdzone wymiary' in a and 'Logo.png' not in a and 'PNG:' not in a and 'GLB 2.0:' not in a;cp=cur
    if i==5:assert cur==cp
    if i in (6,7):assert json.loads(raw)['rows']==[] and cur==cp
    page.screenshot(path=str(ROOT/f'pairedreuse069-{i}.png'));print('PASS native Windows paired reuse',i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}=={**FILES,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION};close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
