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
   last=send("Przeczytaj RSS https://www.nasa.gov/feed/","RSS — publiczny kanał NASA","feed058-rss.png")
   assert "Data zadeklarowana w kanale:" in last.inner_text() and ("https://science.nasa.gov/" in last.inner_text() or "https://www.nasa.gov/" in last.inner_text()) and "nie odczytałem artykułu" in last.inner_text()
   send("Przeczytaj RSS https://www.nasa.gov/feed/","zapisany odczyt, bez ponownego łączenia","feed058-cache.png")
   last=send("Odczytaj Atom https://github.com/godotengine/godot/releases.atom","Atom — publiczny kanał","feed058-atom.png")
   assert "https://github.com/godotengine/godot/releases/tag/" in last.inner_text() and "Data zadeklarowana w kanale:" in last.inner_text()
   send("Przeczytaj RSS https://localhost/feed","Nie potwierdziłem publicznego kanału","feed058-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: live public NASA RSS and GitHub Atom title/date/link metadata, cached repeat and private host held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
