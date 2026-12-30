"""Actual Chromium public file text range without model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 p,url=launch()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   def close():
    page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");p.communicate(timeout=20);assert p.returncode==0
   last=send("Pokaż kod z repozytorium godotengine/godot plik core/math/vector2.h wiersze 1-4","Publiczny odczyt kodu godotengine/godot/core/math/vector2.h, blob","githubfile058-code.png");assert "1: /" in last.inner_text() and "2: " in last.inner_text() and "4: " in last.inner_text() and "Źródło: https://github.com/godotengine/godot/blob/" in last.inner_text()
   send("Pokaż kod z repozytorium godotengine/godot plik core/math/vector2.h wiersze 1-4","Zapisany odczyt, bez ponownego łączenia","githubfile058-cache.png")
   send("Pokaż kod z repozytorium godotengine/godot plik core/math/vector2.h wiersze 1-40","Nie potwierdziłem publicznego odczytu kodu","githubfile058-held.png")
   assert not (d/'core').exists()
   close();browser.close()
  print("PASS actual Windows UI: public Github Godot exact file range, validated blob and link, cached repeat, overlong range held, no local file")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
