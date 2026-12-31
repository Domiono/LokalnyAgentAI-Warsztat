"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={}
 original={}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Dodaj zadanie do projektu: Popraw model drzewa","Dodałem zadanie projektu nr 1","projecttasks062-add.png")
   send("Pokaż zadania projektu","[otwarte] Popraw model drzewa","projecttasks062-list.png")
   send("Oznacz zadanie projektu 1 jako zrobione","zrobione (oznaczenie użytkownika)","projecttasks062-done.png")
   send("Co zostało do zrobienia w projekcie?","1 zakończone","projecttasks062-status.png")
   send("Dodaj zadanie do projektu: adres example@example.invalid","Nie zapisuję danych dostępowych","projecttasks062-private.png")
   send("Wznów zadanie projektu 1","otwarte","projecttasks062-reopen.png")
   send("Pokaż zadania projektu","1 otwarte, 0 zakończone","projecttasks062-reopened.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: project task lifecycle, private held, no code or model execution")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
