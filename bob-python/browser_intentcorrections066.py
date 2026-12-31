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
   send(SAVE,"Zapamiętałem poprawkę intencji","intentcorrections066-learned.png")
   send(SECOND_SAVE,"Zapamiętałem poprawkę intencji","intentcorrections066-second.png")
   page.goto("about:blank");page.goto(url)
   result=send(PHRASE,"Zalecany odczyt","intentcorrections066-recommend.png").inner_text()
   assert TARGET in result and "Suma: 12" not in result and "Jeszcze nie odczytuję zawartości" in result
   result=send(SECOND,"Zalecany odczyt","intentcorrections066-json.png").inner_text()
   assert SECOND_TARGET in result and "Powtórzone klucze w tych samych obiektach JSON" not in result
   send(TARGET,"Suma: 12","intentcorrections066-explicit.png")
   (d/"Dane.csv").unlink();send(PHRASE,"Poprawka intencji nie jest już potwierdzona","intentcorrections066-stale.png")
   send(REPLACE,"Zapamiętałem poprawkę intencji","intentcorrections066-replaced.png")
   send(PHRASE,"Nowe.csv","intentcorrections066-current.png")
   send(LIST,"Sprawdz obroty kwartalu","intentcorrections066-list.png")
   send(REMOVE,"Usunąłem poprawkę intencji","intentcorrections066-drop.png")
   assert (d/"Nowe.csv").read_bytes()==CSV2 and (d/"Config.json").read_bytes()==JSON
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: exact learned correction recommendation, explicit read separate, missing file held, rebind/drop")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
