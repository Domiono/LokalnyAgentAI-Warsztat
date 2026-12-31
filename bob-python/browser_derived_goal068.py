"""Actual Windows browser chat, real exclusive output files and durable receipt."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from derived_goal_fixture068 import RAW,STEPS,EXPECTED_RGB
from image_palette055 import decode_opaque
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);(d/'grafika.png').write_bytes(RAW);memory=d/'memory.sqlite';env={**os.environ,'HOME':td,'USERPROFILE':td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def cp():
  with sqlite3.connect(memory) as db:
   row=db.execute("SELECT value FROM chat_options WHERE name='local_artifact_receipt068'").fetchone();return None if row is None else json.loads(row[0])
 try:
  url=p.stdout.readline().strip().split('adres: ',1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000);first=None;saved=None
   for i,(q,e) in enumerate(STEPS):
    if i==4:(d/'mini.png').write_bytes(b'tampered')
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'derivedgoal068-{i}.png'))
    if i==0:
     first=(d/'mini.png').read_bytes();assert decode_opaque(first)==(64,32,EXPECTED_RGB);saved=cp();assert saved['phase']=='verified' and saved['spec']['output_sha']==hashlib.sha256(first).hexdigest();(ROOT/'derivedgoal068-output.png').write_bytes(first)
    if i in (1,2,3):assert (d/'mini.png').read_bytes()==first and cp()==saved
    if i in (4,5):assert (d/'mini.png').read_bytes()==b'tampered' and cp()['phase']=='blocked'
    if i==6:assert cp() is None and (d/'mini.png').read_bytes()==b'tampered'
    if i==7:
     out=(d/'druga.png').read_bytes();assert decode_opaque(out)==(64,32,EXPECTED_RGB);assert cp()['spec']['output_sha']==hashlib.sha256(out).hexdigest()
   assert (d/'grafika.png').read_bytes()==RAW;page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0;print('PASS actual Windows UI derived goal, exact pixels/source/hash, collision, tamper, receipt-only discard')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
