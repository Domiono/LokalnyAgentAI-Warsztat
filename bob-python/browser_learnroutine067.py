"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from learn_routine_fixture067 import *
 (d/"Dane.csv").write_bytes(CSV);(d/"Config.json").write_bytes(JSON)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(PLAN,"Suma: 12","learnroutine067-first.png")
   (d/"Dane.csv").write_bytes(CSV_CHANGED)
   send(LEARN_PLAN,"Nie zapamiętałem planu","learnroutine067-stale.png")
   (d/"Dane.csv").write_bytes(CSV)
   send(PLAN,"Suma: 12","learnroutine067-current.png")
   send(LIST,"Rutyny wybranego projektu: 0","learnroutine067-intervening.png")
   send(LEARN_PLAN,"Nie zapamiętałem planu","learnroutine067-intervening-hold.png")
   send(PLAN,"Suma: 12","learnroutine067-replay.png")
   send(LEARN_PLAN,"Zapamiętałem sprawdzony plan jako rutynę Kontrola","learnroutine067-saved.png")
   (d/"Dane.csv").write_bytes(CSV_CHANGED);(d/"Config.json").write_bytes(JSON_CHANGED)
   page.goto("about:blank");page.goto(url)
   result=send(RUN_PLAN,"Suma: 20","learnroutine067-new-values.png").inner_text();assert "JSON: 0." in result
   assert (d/"Dane.csv").read_bytes()==CSV_CHANGED and (d/"Config.json").read_bytes()==JSON_CHANGED
   send(LIST,"Kontrola — 2 kroków","learnroutine067-list.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: learn actual completed multi-read plan, stale/intervening held, updated data rerun after reload")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
