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
    send("Naucz sie poprawki intencji: "+label+" => "+target,"Zapamiętałem poprawkę intencji","readfeedback067-learn-"+str(i)+".png")
   query="Znajdz podobny odczyt: Ile obrotow w kwartale?"
   original=send(query,"Podobne zapamiętane odczyty","readfeedback067-initial.png").inner_text()
   assert "1. "+LESSONS[0][0] in original
   send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-select.png")
   send("Ten zapamietany odczyt byl trafny","Nie zapisałem wyboru","readfeedback067-no-proof.png")
   send(query,"Podobne zapamiętane odczyty","readfeedback067-query.png")
   send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-select2.png")
   send(LESSONS[3][1],"Suma: 12","readfeedback067-read.png")
   send("Ten zapamietany odczyt byl trafny","Zapamiętałem trafny wybór","readfeedback067-accepted.png")
   page.goto("about:blank");page.goto(url)
   ranked=send(query,"wcześniej potwierdzony wybór","readfeedback067-ranked.png").inner_text()
   assert "1. "+LESSONS[3][0] in ranked
   send("Wybierz zapamietany odczyt 2","Wybrany zapamiętany odczyt","readfeedback067-other.png")
   send("Odrzuc te zapamietana propozycje","Zapamiętałem odrzucenie","readfeedback067-rejected.png")
   ranked=send(query,"Pominąłem 1","readfeedback067-suppressed.png").inner_text()
   assert "1. "+LESSONS[3][0] in ranked and "2. "+LESSONS[0][0] not in ranked
   send("Pokaz wybory zapamietanych odczytow","trafne 1, odrzucone 1","readfeedback067-list.png")
   send("Usun wybory zapamietanych odczytow","Usunąłem wybory","readfeedback067-clear.png")
   answer=send(query,"Podobne zapamiętane odczyty","readfeedback067-reset.png").inner_text()
   assert "1. "+LESSONS[0][0] in answer and "wcześniej potwierdzony wybór" not in answer
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: user feedback changes rank only after actual matching read, rejection suppresses same context, clear resets")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
