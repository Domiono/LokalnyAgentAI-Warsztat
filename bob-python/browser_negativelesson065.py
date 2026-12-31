"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from negative_lesson_fixture065 import *
 (d/"cost.py").write_bytes(OLD);(d/"Tests.csv").write_bytes(FAIL_CSV)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zaliczone 0/3","negativelesson065-tests.png")
   send(REPAIR,"po zmianie 3/3","negativelesson065-proposal.png")
   assert (d/"cost.py").read_bytes()==OLD
   rejected=send(REJECT,"Odrzuciłem poprawkę i zapamiętałem","negativelesson065-learned.png").inner_text()
   assert "regresje 2" in rejected
   page.goto("about:blank");page.goto(url)
   send(REPAIR,"Nie powtarzam propozycji","negativelesson065-blocked.png")
   assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
   (d/"Tests.csv").unlink()
   send(REPAIR,"nie mogę odczytać tego samego pliku dowodowego","negativelesson065-unavailable.png")
   assert page.get_by_role("button",name="Zapisz poprawkę",exact=True).count()==0
   (d/"Tests.csv").write_bytes(PASS_CSV)
   send(REPAIR,"po zmianie 3/3","negativelesson065-changed.png")
   send(REJECT,"Nie zapisałem odrzucenia","negativelesson065-passnotrejected.png")
   expect(page.get_by_role("button",name="Zapisz poprawkę",exact=True)).to_be_visible()
   page.get_by_role("button",name="Odrzuć",exact=True).click()
   send(CLEAR,"Usunąłem pamięć","negativelesson065-cleared.png")
   assert (d/"cost.py").read_bytes()==OLD and (d/"Tests.csv").read_bytes()==PASS_CSV
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: explicit reject with 2 regressions, blocked repeat after reload, changed CSV permits proposal, passing proposal not rejected, memory clear")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
