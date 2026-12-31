"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from pending_revision_fixture065 import FILES,Q,PREP,EXPECTED,INVALID
 import sqlite3,contextlib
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
   send(Q,"Nie zmieniłem poprzedniej propozycji","pendingrevision065-empty.png")
   send(PREP,"Przygotowałem ograniczoną poprawkę","pendingrevision065-proposal.png")
   send(Q,EXPECTED,"pendingrevision065-revised.png")
   def draft():
    with contextlib.closing(sqlite3.connect(d/'memory.sqlite')) as db:return db.execute("SELECT content FROM chat_patch_draft").fetchone()[0]
   revised=draft();assert "200.0" in revised and "100.0" not in revised
   assert original=={name:(d/name).read_bytes() for name in files}
   send(INVALID,"Poprzednia poprawka nadal czeka","pendingrevision065-invalid.png")
   assert draft()==revised and original=={name:(d/name).read_bytes() for name in files}
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).first.click()
   expect(page.locator("body")).to_contain_text("Zapisano poprawkę")
   assert (d/"Price.py").read_text()==revised
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual revised staged proposal, invalid revision held, approved exact revised bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
