"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from repair_lesson_fixture065 import OLD,FIXED,ALTERED,SAVE,REPAIR,LEARN,CHECK,REPLAY,DROP
 (d/"cost.py").write_bytes(OLD)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zaliczone 0/3","repairlesson065-tests.png")
   send(REPAIR,"po zmianie 3/3","repairlesson065-proposal.png")
   assert (d/"cost.py").read_bytes()==OLD
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"cost.py").read_bytes()==FIXED
   send(LEARN,"ponownie zaliczyła 3/3","repairlesson065-learned.png")
   send(CHECK,"Ponownie zaliczone próby: 3/3","repairlesson065-current.png")
   (d/"cost.py").write_bytes(ALTERED)
   send(REPLAY,"To doświadczenie nie pasuje","repairlesson065-stale.png")
   assert (d/"cost.py").read_bytes()==ALTERED
   (d/"cost.py").write_bytes(OLD)
   page.goto("about:blank");page.goto(url)
   send(REPLAY,"Wróciła dokładnie poprzednia wadliwa wersja","repairlesson065-replay.png")
   assert (d/"cost.py").read_bytes()==OLD
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   result=(d/"cost.py").read_bytes();assert result==FIXED
   (ROOT/"repairlesson065-result.txt").write_bytes(result)
   send(DROP,"Usunąłem lokalne doświadczenie","repairlesson065-drop.png")
   send(CHECK,"Nie mam sprawdzonej naprawy","repairlesson065-missing.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: verified arithmetic repair learned after approved bytes, exact recurrence retested and approved, stale source held, drop")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
