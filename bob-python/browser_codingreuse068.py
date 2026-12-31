"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from coding_reuse_fixture068 import BOOK as FILES,CASES,expected
 TASK=CASES[0][1];EXPECTED=expected(FILES,*CASES[0][2:])
 import sqlite3,contextlib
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
   send("Rezerwacja nie liczy ceny, tylko sprawdź","istniejącą funkcję booking_cost","codingreuse068-readonly.png")
   (d/"test_receipt.py").write_text("from receipt import receipt_total\n\ndef test_receipt():\n    assert receipt_total(2,2) == 4\n")
   send(TASK,"własne próby","codingreuse068-caller-held.png")
   assert (d/"booking.py").read_bytes()==FILES["booking.py"]
   (d/"test_receipt.py").unlink()
   send(TASK,"Powiązane miejsca:","codingreuse068-proposal.png")
   expect(page.locator("#chat-history .bubble").last).to_contain_text("po 4/4")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"another_booking.py").write_bytes(FILES["booking_rules.py"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Projekt, dowody lub testy zmieniły się")
   assert (d/"booking.py").read_bytes()==FILES["booking.py"]
   page.screenshot(path=str(ROOT/"codingreuse068-stale.png"))
   (d/"another_booking.py").unlink()
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano booking.py")
   assert (d/"booking.py").read_bytes()==EXPECTED and (d/"booking_rules.py").read_bytes()==FILES["booking_rules.py"]
   send("Rezerwacja nie liczy ceny, tylko sprawdź","4/4 zaliczone","codingreuse068-recheck.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: existing pure local helper delegated; 1/4 -> 4/4; ambiguity held; exact source bytes approved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
