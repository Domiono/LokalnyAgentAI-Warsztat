"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_vocabulary_fixture065 import *
 (d/"Player.gd").write_bytes(OLD);(d/"Other.gd").write_bytes(OTHER)

 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Nauczyłem się nazwy modułu","vocabulary065-saved.png")
   page.goto("about:blank");page.goto(url)
   result=send(RANGE,"2: var speed = 5","vocabulary065-range.png").inner_text()
   assert "Rozpoznałem moduł sterowanie gracza: Player.gd" in result and "position" not in result
   send(NEXT,"4:     position.x += speed","vocabulary065-followup.png")
   (d/"Player.gd").write_bytes(CHANGED)
   result=send(READ,"speed = 7","vocabulary065-fresh.png").inner_text()
   assert "Plik zmienił się od nadania nazwy" in result
   (d/"Player.gd").unlink()
   (d/"PlayerNew.gd").write_bytes(CHANGED)
   send(READ,"Nie szukam zamiennika","vocabulary065-missing.png")
   send(REPLACE,"Nauczyłem się nazwy modułu","vocabulary065-replaced.png")
   send(READ,"speed = 9","vocabulary065-other.png")
   send(REMOVE,"Usunąłem nazwę modułu","vocabulary065-drop.png")
   send(READ,"Nie znam tej nazwy modułu","vocabulary065-deleted.png")
   assert (d/"PlayerNew.gd").read_bytes()==CHANGED and (d/"Other.gd").read_bytes()==OTHER
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: persistent user project vocabulary routes normal line read and contextual followup; current changed source, missing hold, explicit rebind/drop")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
