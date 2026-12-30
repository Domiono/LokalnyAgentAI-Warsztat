"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("A na GitHubie?","Najpierw wyszukaj publiczny temat","switch058-held.png")
   last=send("Wyszukaj w GitHubie Godot","Wyłącznie publiczne repozytoria GitHub","switch058-previous.png")
   assert "https://github.com/" in last.inner_text() and "Wyniki publicznego wyszukiwania: Godot" in last.inner_text()
   last=send("A w Wikipedii?","Wyniki tylko z polskiej Wikipedii","switch058-wiki.png")
   assert "https://pl.wikipedia.org/wiki/" in last.inner_text() and "Wyniki publicznego wyszukiwania: Godot" in last.inner_text()
   last=send("A w Crossref?","Crossref","switch058-crossref.png")
   assert "https://doi.org/" in last.inner_text() and "Wyniki publicznego wyszukiwania: Godot" in last.inner_text()
   send("Jak masz na imię?","Mam na imię","switch058-unrelated.png")
   send("A w Wikipedii?","Najpierw wyszukaj publiczny temat","switch058-unrelated-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: natural terse source switch on same public query across real GitHub, Wikipedia and Crossref, no prior/unrelated context held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
