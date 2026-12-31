"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from requirements_transfer_fixture069 import *
 (d/"cost.py").write_bytes(OLD);(d/"total.py").write_bytes(DEST)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18142','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);expect(page.locator('#chat-input')).to_have_value(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zaliczone 0/3","requirementstransfer069-source-tests.png")
   send(REPAIR,"po zmianie 3/3","requirementstransfer069-source-proposal.png")
   assert (d/"cost.py").read_bytes()==OLD
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"cost.py").read_bytes()==FIXED
   send(LEARN,"ponownie zaliczyła 3/3","requirementstransfer069-learned.png")
   send(COPY,"Nie skopiowałem sprawdzonych testów","requirementstransfer069-before.png")
   send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","requirementstransfer069-no-independent.png")
   send(INHERIT,"odziedziczonych przykładach: 0/3","requirementstransfer069-copy.png")
   assert (d/"cost.py").read_bytes()==FIXED and (d/"total.py").read_bytes()==DEST
   expect(page.get_by_role("button",name="Zapisz poprawkę",exact=True)).to_have_count(0)
   send(INHERIT,"0 nowych zapisanych prób","requirementstransfer069-identical.png")
   page.goto("about:blank");page.goto(url)
   send(RUN,"Zaliczone 0/3","requirementstransfer069-persist.png")
   send(TRANSFER,"Nie przeniosłem sprawdzonej naprawy","requirementstransfer069-still-inherited.png")
   assert (d/"cost.py").read_bytes()==FIXED and (d/"total.py").read_bytes()==DEST
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: verified source user examples inherited into buggy sibling, target fails, no automatic repair")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
