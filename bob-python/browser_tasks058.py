"""Actual Chromium chat across full local backend restart."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 p,url=launch()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   def close():
    page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");p.communicate(timeout=20);assert p.returncode==0
   send("Dodaj zadanie do listy: Zorza QA","zadanie 1","tasks058-add1.png")
   send("Dodaj zadanie do listy: Lato QA","zadanie 2","tasks058-add2.png")
   send("Dodaj zadanie do listy: Zorza QA","Nie dodaję duplikatu","tasks058-dupe.png")
   send("Oznacz zadanie 1 jako wykonane","Oznaczyłem zadanie 1 jako wykonane","tasks058-done.png")
   close();p,url=launch();page.goto(url)
   last=send("Pokaż listę zadań","1. [wykonane] Zorza QA","tasks058-reopenapp.png");assert "2. [otwarte] Lato QA" in last.inner_text()
   send("Otwórz ponownie zadanie z listy 1","Oznaczyłem zadanie 1 jako otwarte","tasks058-reopen.png")
   send("Usuń zadanie z listy 2","Usunąłem zadanie 2","tasks058-remove.png")
   send("Dodaj zadanie do listy: Trzeci QA","zadanie 3","tasks058-add3.png")
   last=send("Pokaż listę zadań","2 otwartych, 0 wykonanych","tasks058-final.png");assert "3. [otwarte] Trzeci QA" in last.inner_text() and "Lato QA" not in last.inner_text()
   close();browser.close()
  print("PASS actual Windows UI: local tasks persisted across full backend restart, duplicate held, done/reopen/remove and monotonic new ID")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
