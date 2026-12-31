"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from startup_impact_fixture063 import BEFORE,AFTER,EXPECTED,verify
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
   send("Sprawdź wpływ zmian kodu na start Godot","Nie ma punktu kontrolnego","startupimpact063-empty.png")
   send("Zapisz punkt kontrolny kodu projektu","4 plików kodu","startupimpact063-saved.png")
   for k,v in AFTER.items():(d/k).write_bytes(v)
   (d/"missing_base.gd").unlink()
   for i in range(2):
    last=send("Które zmiany kodu wpływają na start Godot",EXPECTED,"startupimpact063-diff"+str(i)+".png")
    for x in ("Sprawdź po zmianie: child.gd, new.gd","Przywróć lub popraw odwołanie: missing_base.gd","Niepotwierdzony wpływ: unrelated.py"):assert x in last.inner_text(),last.inner_text()
   for k,v in AFTER.items():assert (d/k).read_bytes()==v
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  import sqlite3,json
  db=sqlite3.connect(d/'memory.sqlite')
  try:raw=db.execute("SELECT value FROM chat_options WHERE name='project_checkpoint062'").fetchone()[0]
  finally:db.close()
  verify(raw)
  (ROOT/'startupimpact063-state.json').write_text(raw,encoding="utf-8")
  print("PASS Windows UI: changed reachable code identified; missing removed reference, unconfirmed unrelated, baseline preserved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
