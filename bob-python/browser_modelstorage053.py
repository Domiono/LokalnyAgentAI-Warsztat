"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 modeldir=ROOT/"models";modeldir.mkdir(exist_ok=True)
 model=modeldir/"bielik-15b-chat.gguf";part=model.with_suffix(".part")
 assert not model.exists() and not part.exists()
 model.write_bytes(b"synthetic");part.write_bytes(b"part")
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Ile miejsca zajmują modele?","13 B","modelstorage053.png")
   body=last.inner_text();assert "Bielik 1,5B" in body and "częściowe pobieranie" in body and "rozmiar niezgodny" in body and "nie zużycie RAM-u" in body and "Wolne miejsce" in body
   assert model.read_bytes()==b"synthetic" and part.read_bytes()==b"part"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: known saved/partial model file sizes, real free disk, distinct from RAM, unchanged synthetic markers")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
  model.unlink();part.unlink()
