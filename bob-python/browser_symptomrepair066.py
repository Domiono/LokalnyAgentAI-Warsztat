"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from symptom_repair_fixture066 import FILES,TASK,EXPECTED,SAVE1,SAVE2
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
   for q in (SAVE1,SAVE2):send(q,"Zapamiętałem testy dla","symptomrepair066-memory-"+str(q==SAVE2)+".png")
   def saved():
    with contextlib.closing(sqlite3.connect(d/'memory.sqlite')) as db:return db.execute("SELECT value FROM chat_options WHERE name='saved_math_cases059'").fetchone()[0]
   memory=saved()
   send(TASK,"Powiązany plik: Camera.py","symptomrepair066-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files} and saved()==memory
   (d/"Screen.py").write_text("pass",encoding="utf-8")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Projekt, dowody lub zapisane próby zmieniły się")
   assert (d/"Camera.py").read_bytes()==FILES["Camera.py"]
   page.screenshot(path=str(ROOT/"symptomrepair066-stale.png"))
   (d/"Screen.py").write_bytes(FILES["Screen.py"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano Camera.py")
   assert (d/"Camera.py").read_bytes()==EXPECTED and (d/"Audio.py").read_bytes()==FILES["Audio.py"] and saved()==memory
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural symptom repaired only related source, stale caller evidence held, approved exact bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
