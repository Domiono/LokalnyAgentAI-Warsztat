"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_patch_tests_fixture065 import FILES,Q,PREP,EXPECTED,SAVE1,SAVE2
 from asset_group_repair_fixture063 import FILES as ASSETS,Q as GROUPQ,RESULT
 import sqlite3,contextlib
 FILES={**FILES,**ASSETS}
 files=FILES
 for name,content in files.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,"Nie mam jednej aktualnej poprawki","approvalregression065-empty.png")
   for q in (SAVE1,SAVE2):send(q,"Zapamiętałem testy dla","approvalregression065-memory-"+str(q==SAVE2)+".png")
   def saved():
    with contextlib.closing(sqlite3.connect(d/'memory.sqlite')) as db:return db.execute("SELECT value FROM chat_options WHERE name='saved_math_cases059'").fetchone()[0]
   memory=saved()
   send(PREP,"Przygotowałem ograniczoną poprawkę","approvalregression065-proposal.png")
   page.get_by_role('button',name='Zapisz poprawkę',exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Zatrzymałem zapis: potwierdzone regresje zapisanych prób: 1")
   expect(page.get_by_role('button',name='Zapisz poprawkę',exact=True)).to_be_visible()
   page.screenshot(path=str(ROOT/"approvalregression065-blocked.png"))
   assert saved()==memory and original=={name:(d/name).read_bytes() for name in files}
   page.get_by_role('button',name='Odrzuć',exact=True).first.click()
   send(GROUPQ,RESULT,"approvalregression065-group.png")
   page.get_by_role('button',name='Zapisz grupę',exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("pliki bez prób 2")
   assert saved()==memory
   assert (d/"Price.py").read_bytes()==FILES["Price.py"]
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual save click held confirmed regression despite equal pass count; no-test group approved with transparent status")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
