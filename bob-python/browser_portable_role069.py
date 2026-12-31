"""Actual Windows source and destination projects, same portable role code, independent proof."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from portable_role_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);a=d/'source';b=d/'destination';a.mkdir();b.mkdir();memory=d/'memory.sqlite';env={**os.environ,'HOME':td,'USERPROFILE':td}
 for folder,files in ((a,SOURCE),(b,DEST)):
  for n,data in files.items():(folder/n).write_bytes(data)
 def record(key):
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute('SELECT value FROM chat_options WHERE name=?',(key,)).fetchone();return row[0] if row else None
 def start(browser,folder):
  child=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(folder),'--port','18111','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return child,page
 def close(child,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');child.communicate(timeout=20);assert child.returncode==0;page.close()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);child,page=start(browser,a);expect.set_options(timeout=60000)
  try:
   def submit(q,e,i):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'portablerole069-{i}.png'));return last.inner_text()
   submit(SOURCE_Q,'3/3 ma odczyt',0);submit(LEARN,'Zapamiętałem nazwany sposób',1)
   code=extract(submit(EXPORT,'Kod sposobu: '+CODE,2));old=record('goal_workflow_shape068');cp=record('local_goal_checkpoint068')
   close(child,page);child,page=start(browser,b)
   submit(EXPORT,'Nie mam takiego',3);submit(ask(code),'Kod sposobu nie jest dowodem',4);assert record('goal_workflow_shape068')==old and record('local_goal_checkpoint068')==cp
   submit('Nie','Anulowałem',5);submit(ask(code),'Kod sposobu nie jest dowodem',6);assert record('goal_workflow_shape068')==old and record('local_goal_checkpoint068')==cp
   (b/'Nowa.png').write_bytes(HASH_BYTES);(b/'Inne.json').write_bytes(MUTATION)
   ans=submit('Tak, sprawdz','3/3 ma odczyt',7);assert hashlib.sha256(HASH_BYTES).hexdigest() in ans and 'Powtórzone klucze w tych samych obiektach JSON: 3' in ans and record('goal_workflow_shape068')==old
   submit(LEARN,'Zapamiętałem nazwany sposób',8);rows=json.loads(record('goal_workflow_shape068'))['rows'];assert len(rows)==2 and len({r['project'] for r in rows})==2
   assert extract(submit(EXPORT,'Kod sposobu: '+CODE,9))==code
   assert {n:(a/n).read_bytes() for n in SOURCE}==SOURCE and {n:(b/n).read_bytes() for n in DEST}=={**DEST,'Nowa.png':HASH_BYTES,'Inne.json':MUTATION}
   close(child,page);print('PASS Windows actual portable recipe in two projects with fresh proof and separate named memories',flush=True)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
