"""Actual Windows browser chat, real exclusive output files and durable receipt."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from derived_follow_fixture068 import RAW,STEPS,MUTATIONS,pixels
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
   page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000);first=small=final=saved=None
   for i,(q,e) in enumerate(STEPS):
    for name,raw in MUTATIONS.get(i,{}).items():(d/name).write_bytes(raw)
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f'derivedfollow068-{i}.png'))
    if i==0:first=(d/'mini.png').read_bytes();assert decode_opaque(first)==(128,64,pixels(128));saved=cp()
    if i in (1,2):assert cp()==saved and not (d/'mini_64px_2.png').exists()
    if i==3:
     small=(d/'mini_64px_2.png').read_bytes();assert decode_opaque(small)==(64,32,pixels(64));assert cp()['spec']['source_sha']==hashlib.sha256(first).hexdigest();(ROOT/'derivedfollow068-output.png').write_bytes(small)
    if i==4:
     final=(d/'najmniejsza.png').read_bytes();assert decode_opaque(final)==(32,16,pixels(32));saved=cp();assert saved['spec']['source_sha']==hashlib.sha256(small).hexdigest() and saved['spec']['output_sha']==hashlib.sha256(final).hexdigest()
    if i==5:assert cp()==saved and (d/'najmniejsza.png').read_bytes()==final
    if i==6:assert cp()==saved
    if i==8:assert not (d/'stale.png').exists() and (d/'fresh.png').read_bytes()==b'tampered'
   assert (d/'grafika.png').read_bytes()==RAW and (d/'mini.png').read_bytes()==first and (d/'mini_64px_2.png').read_bytes()==small and (d/'mini_64px.png').read_bytes()==b'existing collision';page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
  p.communicate(timeout=20);assert p.returncode==0;print('PASS actual Windows UI contextual derived PNG, proposal/confirmation, exact source/hash, collision/stale held')
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
