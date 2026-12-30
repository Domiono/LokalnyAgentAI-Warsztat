"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 import base64
 files={k:base64.b64decode(v) for k,v in {'colors.png': 'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAGklEQVR4nGP4z8CAFeEQ/o9LeFTDqIZhoAEAker/AZWwmigAAAAASUVORK5CYII=', 'bad.png': 'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAGklEQVR4nGP4z8CAFeEQ/o9LeFTDqIZhoAEAker/AZWwmigAAAAASUVORK5CYA==', 'alpha.png': 'iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAYAAAAf8/9hAAAAG0lEQVR4nGP4z8DAQAmmSPOoAaMGjBowmAwAAJj5/wEHQVoDAAAAAElFTkSuQmCC'}.items()}
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Pokaż dominujące kolory obrazu w pliku colors.png","Dominujące kolory PNG (16 × 16, próbki 256)","palette055-found.png")
   body=last.inner_text()
   for value in ("#FF0000 — 50,0%","#0000FF — 50,0%"):assert value in body,body
   send("Pokaż dominujące kolory obrazu w pliku bad.png","Nie potwierdziłem palety pliku bad.png","palette055-bad.png")
   send("Pokaż dominujące kolory obrazu w pliku alpha.png","Nie potwierdziłem palety pliku alpha.png","palette055-alpha.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: dominant colors in local opaque PNG, actual two equal color groups, corrupt/alpha held, files unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
