"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from intent_corrections_fixture066 import *
 (d/"Dane.csv").write_bytes(CSV);(d/"Nowe.csv").write_bytes(CSV2);(d/"Config.json").write_bytes(JSON)

 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zapamiętałem poprawkę intencji","intenthealth067-learned.png")
   send(SECOND_SAVE,"Zapamiętałem poprawkę intencji","intenthealth067-second.png")
   audit="Sprawdz wszystkie zapamietane odczyty projektu"
   send(audit,"Potwierdzone 2/2; wstrzymane 0","intenthealth067-initial.png")
   (d/"Dane.csv").write_bytes(b"Nazwa;Inna\nA;5\n")
   send(audit,"Potwierdzone 1/2; wstrzymane 1","intenthealth067-invalid.png")
   page.goto("about:blank");page.goto(url)
   send(PHRASE,"Nie proponuję go","intenthealth067-held.png")
   send("Znajdz podobny odczyt: Ile obrotow w kwartale?","Nie proponuję go","intenthealth067-context-held.png")
   send(SECOND,"Zalecany odczyt","intenthealth067-unaffected.png")
   (d/"Dane.csv").write_bytes(CSV2)
   send(PHRASE,"Nie proponuję go","intenthealth067-explicit-reaudit.png")
   send(audit,"Potwierdzone 2/2; wstrzymane 0","intenthealth067-valid-again.png")
   result=send(PHRASE,"Zalecany odczyt","intenthealth067-recommend.png").inner_text()
   assert TARGET in result and "Suma:" not in result
   send(TARGET,"Suma: 20","intenthealth067-manual.png")
   send("Usun wyniki audytu odczytow projektu","Usunąłem wyniki audytu","intenthealth067-clear.png")
   send("Pokaz wyniki audytu odczytow projektu","bez audytu 2","intenthealth067-cleared.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: read audit detects changed schema, exact/contextual hold, unrelated valid mapping usable, explicit re-audit recovers")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
