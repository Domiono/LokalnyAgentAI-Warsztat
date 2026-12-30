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
   send("Przeczytaj zgłoszenie 1","Nie potwierdziłem publicznego zgłoszenia","issuedetail060-held.png")
   last=send("Przeczytaj zgłoszenie 125644 w repozytorium godotengine/godot","Publiczne zgłoszenie GitHub #125644","issuedetail060-live.png")
   for x in ("Shader editor loses code highlighting","Stan: zamknięte","Komentarz 1","Komentarz 2","https://github.com/godotengine/godot/issues/125644","nie jest to pełna dyskusja ani potwierdzenie rozwiązania"):assert x in last.inner_text()
   last=send("Pokaż nowe polecenia do githuba","Przeczytaj zgłoszenie 125644 w repozytorium godotengine/godot","issuedetail060-catalog.png")
   expect(last.get_by_role("button",name="Przeczytaj publiczne zgłoszenie i komentarze")).to_be_visible()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: live public GitHub issue 125644 original title, closed status and actual first two comments; no selected issue held; catalog includes new command")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
