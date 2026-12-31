"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from intent_retrieve_fixture066 import *
 (d/"Dane.csv").write_bytes(CSV);(d/"Archiwum.csv").write_bytes(CSV);(d/"Config.json").write_bytes(JSON);(d/"Raport.txt").write_bytes(b"report")

 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   for i,(label,target) in enumerate(LESSONS):
    send("Naucz sie poprawki intencji: "+label+" => "+target,"Zapamiętałem poprawkę intencji","intentretrieve066-learn-"+str(i)+".png")
   page.goto("about:blank");page.goto(url)
   query="Znajdz podobny odczyt: Ile obrotow w kwartale?"
   answer=send(query,"Podobne zapamiętane odczyty","intentretrieve066-ranked.png").inner_text()
   assert "1. "+LESSONS[0][0] in answer and "2. "+LESSONS[3][0] in answer and LESSONS[0][1] not in answer
   selected=send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","intentretrieve066-selected.png").inner_text()
   assert LESSONS[3][1] in selected and "Suma: 12" not in selected
   send("Wybierz zapamietany odczyt 2","Lista podobnych odczytów nie jest już aktualna","intentretrieve066-stale.png")
   send(LESSONS[3][1],"Suma: 12","intentretrieve066-explicit.png")
   send("Znajdz podobny odczyt: Sprawdz obroty kwartalu i wyslij dane","Nie znalazłem bezpiecznego podobnego odczytu","intentretrieve066-unsafe.png")
   send(query,"Podobne zapamiętane odczyty","intentretrieve066-again.png")
   (d/"Dane.csv").unlink();send("Wybierz zapamietany odczyt 1","Lista podobnych odczytów nie jest już aktualna","intentretrieve066-path.png")
   send("Znajdz podobny odczyt: Pokaz klucze ustawienia","klucze JSON","intentretrieve066-json.png")
   assert (d/"Archiwum.csv").read_bytes()==CSV
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: contextual retrieval returns ranked verified lessons, explicit selection only, actual manual read, unsafe/stale holds")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
