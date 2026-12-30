"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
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
   send("Sprawdź repozytorium 1","Nie potwierdziłem publicznych informacji","overview061-held.png")
   last=send("Sprawdź repozytorium godotengine/godot czy jest aktywne","Publiczne repozytorium GitHub: godotengine/godot","overview061-live.png")
   for x in ("Stan: niezarchiwizowane","Ostatni push wg GitHub:","Domyślna gałąź:","Licencja wykryta przez GitHub: MIT","README: README.md (zweryfikowany blob","https://github.com/godotengine/godot/blob/","Nie pobierałem projektu ani nie uruchamiałem kodu"):assert x in last.inner_text(),last.inner_text()
   assert "It provides a users" not in last.inner_text()
   assert "Krótki cytat z README:" in last.inner_text() or "Nie znalazłem krótkiego ciągłego fragmentu" in last.inner_text()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: live public Godot repository metadata, verified README blob and URL; no selected repository held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
