"""Actual UI verifies only the deferred route, not live Commons functionality."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui,commons_images059;gui.public_status=lambda:True;commons_images059.run=lambda *args:(_ for _ in ()).throw(AssertionError('Unexpected network request'));gui.main()"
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
   last=send("Wyszukaj tekstury w Wikimedia Commons wood texture","wstrzymałem automatyczne metadane","commons059-deferred.png")
   assert "Nie wysłałem zapytania" in last.inner_text() and "https://commons.wikimedia.org/wiki/File%3A" not in last.inner_text()
   send("Wyszukaj w Wikimedia Commons password secret","Nie wysłałem zapytania","commons059-deferred-private.png")
   last=send("Znajdź polecenia do Commons","Nie znalazłem pasującego przykładu","commons059-deferred-catalog.png")
   assert last.get_by_role("button",name="Szukaj tekstur w Commons").count()==0
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: Commons deliberately deferred, no network dispatch, no catalog offer; NOT a live feature")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
