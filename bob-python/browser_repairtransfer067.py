"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from repair_transfer_fixture067 import *
 (d/"cost.py").write_bytes(OLD);(d/"total.py").write_bytes(DEST)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zaliczone 0/3","repairtransfer067-source-tests.png")
   send(REPAIR,"po zmianie 3/3","repairtransfer067-source-proposal.png")
   assert (d/"cost.py").read_bytes()==OLD
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"cost.py").read_bytes()==FIXED
   send(LEARN,"ponownie zaliczyła 3/3","repairtransfer067-learned.png")
   send(SAME_TEST,"Zaliczone 0/3","repairtransfer067-same-tests.png")
   send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","repairtransfer067-independent-held.png")
   send("Usun zapisane testy w total.py","Usunąłem","repairtransfer067-clear-target.png")
   send(DEST_TEST,"Zaliczone 0/3","repairtransfer067-target-tests.png")
   send(TRANSFER,"Drugi plik: przed 0/3, po 3/3","repairtransfer067-proposal.png")
   assert (d/"total.py").read_bytes()==DEST
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"total.py").read_bytes()==DEST_FIXED and (d/"cost.py").read_bytes()==FIXED
   (d/"total.py").write_bytes(DEST)
   send(TRANSFER,"Drugi plik: przed 0/3, po 3/3","repairtransfer067-again.png")
   (d/"cost.py").write_bytes(FIXED.replace(b" + 7",b" + 8"))
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("body")).to_contain_text("Zmieniono testy, plik lub projekt")
   assert (d/"total.py").read_bytes()==DEST
   page.screenshot(path=str(ROOT/"repairtransfer067-stale-approval.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: learned arithmetic edit transfers to renamed function only with distinct tests, explicit approval and stale-source guard")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
