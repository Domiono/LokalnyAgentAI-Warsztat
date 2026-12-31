"""Actual Windows native chat review, synthetic independent caller regression."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from review_checks_fixture068 import *
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,body in FILES.items():(d/name).write_bytes(body)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,expected,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(expected);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/(label+".png")));return last
   send(GOAL,"po 4/4","reviewchecks068-proposal")
   assert {k:(d/k).read_bytes() for k in FILES}==FILES
   last=send(REVIEW,"utracone 3","reviewchecks068-regression")
   expect(last).to_contain_text("oczekiwano 82, obecnie 82, po zmianie 122")
   expect(last).to_contain_text("invoice.py:1 korzysta z rates.py")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Zatrzymałem zapis: ta poprawka powoduje potwierdzoną utratę")
   assert {k:(d/k).read_bytes() for k in FILES}==FILES
   page.screenshot(path=str(ROOT/"reviewchecks068-held.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural local proposal, multi-file independent tests, exact regression explanation, actual approval held and original bytes preserved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
