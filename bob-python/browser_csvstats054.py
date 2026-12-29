"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={"data.csv":'id;cena\na;10,25\nb;2.5\nc;-1\nd;\ne;=1+2\nf;100;extra\n',"ambiguous.csv":"a;a\n1;2\n"}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Podsumuj kolumnę cena w pliku data.csv","liczby 3, puste 1, nieliczbowe 1, niezgodna liczba kolumn 1","csvstats054-report.png")
   body=last.inner_text()
   for value in ("Suma: 11,75","minimum: -1","maksimum: 10,25","średnia (do 6 miejsc): 3,916667","Wynik częściowy"):assert value in body,body
   assert "=1+2" not in body
   send("Podsumuj kolumnę a w pliku ambiguous.csv","Nie potwierdziłem jednej kolumny","csvstats054-held.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: CSV decimal aggregate, partial records and formula exclusion, duplicate header held, file bytes unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
