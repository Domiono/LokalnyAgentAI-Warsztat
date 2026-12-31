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
   send(SAVE,"Zapamiętałem poprawkę intencji","intenttransfer066-learn.png")
   send(SECOND_SAVE,"Zapamiętałem poprawkę intencji","intenttransfer066-json-learn.png")
   (d/"Inne.json").write_bytes(b'{"ready":true}')
   page.goto("about:blank");page.goto(url)
   ask="Zaproponuj odczyt "+PHRASE+" dla pliku Nowe.csv"
   # No actual old/new result values are displayed as part of the transfer recommendation.
   answer=send(ask,"Przeniosłem sprawdzony sposób odczytu","intenttransfer066-csv.png").inner_text()
   command="Podsumuj kolumnę Cena w pliku Nowe.csv"
   assert command in answer and "Suma:" not in answer
   send(command,"Suma: 20","intenttransfer066-explicit.png")
   result=send("Zaproponuj odczyt "+SECOND+" dla pliku Inne.json","Przeniosłem sprawdzony sposób odczytu","intenttransfer066-json.png").inner_text()
   assert "Sprawdź duplikaty kluczy w pliku Inne.json" in result and "Powtórzone klucze w tych samych obiektach JSON" not in result
   (d/"Nowe.csv").write_bytes(b"Nazwa;Inna\nA;8\n")
   send(ask,"Nie przeniosłem sprawdzonego odczytu","intenttransfer066-schema.png")
   (d/"Nowe.csv").write_bytes(CSV2);(d/"Dane.csv").unlink()
   send(ask,"Nie przeniosłem sprawdzonego odczytu","intenttransfer066-stale.png")
   send(LIST,TARGET,"intenttransfer066-unchanged.png")
   assert (d/"Nowe.csv").read_bytes()==CSV2
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: verified transfer of remembered CSV and JSON operation, no values or auto execution, incompatible schema/stale source held, memory unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
