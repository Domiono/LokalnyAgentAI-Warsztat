"""Actual browser chat, real deterministic smoke test and QA-only fault injection."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
# Second invocation introduces one synthetic regression at the tool boundary.
script="""import gui,tool_selfcheck065 as s,units058
gui.public_status=lambda:True
original=s.run
calls=0
def checked():
 global calls
 calls+=1
 if calls==1:return original()
 original_unit=units058.run
 try:
  units058.run=lambda _: 'synthetic QA bad result'
  return original()
 finally:units058.run=original_unit
s.run=checked
gui.main()
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(result,name):
    page.locator('#chat-input').fill("Sprawdz czy twoje narzedzia dzialaja");page.locator('#chat-send').click()
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last.inner_text()
   first=send("6/6 obszarów","selfcheck065-real.png");assert first.count("OK:")==6
   next_result=send("5/6 obszarów","selfcheck065-fault.png");assert "BŁĄD: Kalendarz i jednostki" in next_result
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: real six-capability smoke suite then synthetic unit-conversion fault isolated to named capability")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
