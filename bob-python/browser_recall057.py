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
   send("Zapamiętaj, że Projekt Zorza ma kolor turkusowy.","Zapamiętałem","recall057-save.png")
   send("Zapamiętaj, że Lubię rowery.","Zapamiętałem","recall057-other.png")
   page.goto('about:blank');page.goto(url);expect(page.locator('#chat-history .bubble').last).to_contain_text('Zapamiętałem: Lubię rowery.')
   last=send("Znajdź w pamięci Zorza","1 pasujących informacji","recall057-found.png")
   assert "turkusowy" in last.inner_text() and "rowery" not in last.inner_text()
   send("Zapomnij, że Projekt Zorza ma kolor turkusowy.","Usunąłem tę informację z pamięci","recall057-forget.png")
   send("Znajdź w pamięci Zorza","Nie znalazłem pasującej zapisanej informacji","recall057-absent.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: local memory keyword search after reload, only relevant note, forget removes search result")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
