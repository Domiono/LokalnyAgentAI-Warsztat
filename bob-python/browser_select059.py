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
   send("Przeczytaj wynik 1","Wybierz od 1 do 3 różnych numerów","select059-held.png")
   send("Wyszukaj w GitHubie Godot","Wyłącznie publiczne repozytoria GitHub","select059-search.png")
   last=send("A w Wikipedii?","Wyniki tylko z polskiej Wikipedii","select059-wiki.png")
   import re
   urls=re.findall(r"https://pl\.wikipedia\.org/wiki/[^\s]+",last.inner_text())
   assert len(urls)>=2,urls
   send("Przeczytaj wyniki 1 i 1","Wybierz od 1 do 3 różnych numerów","select059-duplicate.png")
   last=send("Przeczytaj wynik 1","Sprawdziłem publiczne strony (1 ze znalezionych wyników)","select059-read.png")
   body=last.inner_text()
   assert "Wybrane zapisane publiczne wyniki" in body,body
   from urllib.parse import unquote
   exact=last.get_by_role('link',name='Zobacz stronę S1 (nowa karta)')
   expect(exact).to_have_count(1)
   captured=exact.get_attribute('href')
   assert unquote(captured)==unquote(urls[0]),(captured,urls[0])
   expect(last.get_by_role('link',name='Zobacz stronę S2 (nowa karta)')).to_have_count(0)
   send("Przeczytaj wynik 2","Wybierz od 1 do 3 różnych numerów","select059-stale.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: selected one public result from prior actual Wikipedia search, duplicate and stale selection held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
