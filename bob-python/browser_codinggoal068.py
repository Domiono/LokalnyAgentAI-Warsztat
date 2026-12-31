"""Actual Windows chat natural-goal workflow; own synthetic source and tests only."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from coding_goal_fixture068 import *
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
   send(READ_GOAL,"Zakończyłem analizę bez przygotowania zapisu","codinggoal068-readonly")
   assert {k:(d/k).read_bytes() for k in FILES}==FILES
   first=send(PRICE_GOAL,"po 4/4","codinggoal068-price")
   assert "test_checkout.py: 1/4" in first.inner_text();assert (d/"checkout.py").read_bytes()==PRICE
   (d/"test_checkout.py").write_bytes(ASSERTS+b"\n# change\n")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator("#status")).to_contain_text("Projekt, dowody lub testy zmieniły się")
   assert (d/"checkout.py").read_bytes()==PRICE;page.screenshot(path=str(ROOT/"codinggoal068-stale.png"))
   (d/"test_checkout.py").write_bytes(ASSERTS)
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano checkout.py")
   assert (d/"checkout.py").read_bytes()==PRICE_EXPECTED
   second=send(GATE_GOAL,"po 4/4","codinggoal068-gate")
   assert "vip_access.cases.csv: 2/4" in second.inner_text() and (d/"vip_access.py").read_bytes()==GATE
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano vip_access.py")
   assert (d/"vip_access.py").read_bytes()==GATE_EXPECTED and (d/"test_checkout.py").read_bytes()==ASSERTS and (d/"vip_access.cases.csv").read_bytes()==CASES
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows natural goals: local read-only, assert-derived repair, stale held, typed CSV-derived repair, reviewed exact bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
