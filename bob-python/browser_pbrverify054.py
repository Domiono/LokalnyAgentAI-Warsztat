"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last
    try:
     expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    except Exception:
     print("UI status:",page.locator('#status').inner_text(),flush=True)
     print("Last bubble:",ascii(last.inner_text()),flush=True)
     page.screenshot(path=str(ROOT/"pbrverify054-failure.png"))
     raise
    page.screenshot(path=str(ROOT/name));return last
   send("Stwórz teksturę cegły 256","Wygenerowałem cztery mapy materiału","pbrverify054-generated.png")
   import sqlite3,contextlib,hashlib
   with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
    stored=db.execute("SELECT message_id,archive FROM chat_media WHERE archive IS NOT NULL").fetchall()
   assert len(stored)==1 and len(stored[0][1])>100
   send("Jak masz na imię?","Mam na imię","pbrverify054-identity.png")
   send("Sprawdź ostatni materiał PBR","4/4 map poprawnych strukturalnie, 4/4","pbrverify054-verified.png")
   with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
    assert db.execute("SELECT message_id,archive FROM chat_media WHERE archive IS NOT NULL").fetchall()==stored
    db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"damaged test fixture",stored[0][0]));db.commit()
   send("Sprawdź ostatni materiał PBR","Nie potwierdziłem kompletności lub integralności","pbrverify054-corrupt.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: local generated 256 PBR four map structure/edges reverified, no new job, corrupt stored archive rejected")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
