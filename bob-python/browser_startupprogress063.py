"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from startup_progress_fixture063 import FILES,AFTER,verify
 files=FILES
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
   send("Zaplanuj naprawę startu Godot","dodane zadania 3","startupprogress063-plan.png")
   for name,content in AFTER.items():(d/name).write_bytes(content)
   last=send("Sprawdź postęp naprawy startu Godot","obecne 1, nadal brak 1, niepotwierdzone 1; nowe oznaczenia 0","startupprogress063-review.png")
   assert "lost.tres: niepotwierdzony" in last.inner_text()
   send("Pokaż zadania projektu","3 otwarte","startupprogress063-open.png")
   send("Oznacz przywrócone zasoby startowe Godot","nowe oznaczenia 1","startupprogress063-mark.png")
   send("Oznacz przywrócone zasoby startowe Godot","nowe oznaczenia 0","startupprogress063-repeat.png")
   assert AFTER=={name:(d/name).read_bytes() for name in AFTER}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  import sqlite3,json
  db=sqlite3.connect(d/'memory.sqlite')
  try:raw=db.execute("SELECT value FROM chat_options WHERE name='project_tasks062'").fetchone()[0]
  finally:db.close()
  verify(raw)
  (ROOT/'startupprogress063-state.json').write_text(raw,encoding="utf-8")
  print("PASS Windows UI: actual plan review, only restored reachable path marked, unresolved preserved, source unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
