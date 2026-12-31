"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_checkpoint_fixture062 import BEFORE,AFTER,EXPECTED,verify
 files=BEFORE
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Co zmieniło się w kodzie projektu?","Nie ma punktu kontrolnego","checkpoint062-empty.png")
   send("Zapisz punkt kontrolny kodu projektu","3 plików kodu","checkpoint062-saved.png")
   for k,v in AFTER.items():(d/k).write_bytes(v)
   (d/"b.gd").unlink()
   last=send("Co zmieniło się w kodzie projektu?","dodane 1, usunięte 1","checkpoint062-diff.png")
   for x in EXPECTED:assert x in last.inner_text(),last.inner_text()
   last=send("Porównaj kod projektu z punktem kontrolnym","dodane 1, usunięte 1","checkpoint062-repeat.png")
   for x in EXPECTED:assert x in last.inner_text(),last.inner_text()
   (d/"d.py").write_text("token = 'SYNTHETIC_IGNORED_FIELD'\\n")
   last=send("Zapisz stan kodu projektu","Nie potwierdziłem punktu kontrolnego","checkpoint062-held.png")
   assert "SYNTHETIC_IGNORED_FIELD" not in last.inner_text()
   for k,v in AFTER.items():assert (d/k).read_bytes()==v
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  import sqlite3,json
  db=sqlite3.connect(d/'memory.sqlite')
  try:raw=db.execute("SELECT value FROM chat_options WHERE name='project_checkpoint062'").fetchone()[0]
  finally:db.close()
  verify(raw)
  (ROOT/'checkpoint062-state.json').write_text(raw,encoding="utf-8")
  print("PASS Windows UI: actual code checkpoint, added/removed/changed/unchanged, baseline preserved, secret held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
