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
   last=send('Porownaj commity w repozytorium Domiono/LokalnyAgentAI-Warsztat c8e777c976c2a8db9130d99f466c5b46ad489f72 z 71bb328536d72567af20b430c4ffc3335ef8f2ab','GitHub — porównanie dwóch publicznych rewizji',"compare059-live.png")
   body=last.inner_text();assert "do przodu: 1; do tyłu: 0" in body and "normal_audit059.py (added)" in body and "Nie wyświetlam treści diffów" in body,body
   send('Porownaj commity w repozytorium Domiono/LokalnyAgentAI-Warsztat c8e777c976c2a8db9130d99f466c5b46ad489f72 z 71bb328536d72567af20b430c4ffc3335ef8f2ab',"zapisany odczyt, bez ponownego łączenia","compare059-cache.png")
   send('Porownaj commity w repozytorium test/private_key c8e777c976c2a8db9130d99f466c5b46ad489f72 z 71bb328536d72567af20b430c4ffc3335ef8f2ab','Nie potwierdziłem publicznego porównania',"compare059-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: live public GitHub revision comparison, exact ahead and filenames, cache and sensitive repo held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
