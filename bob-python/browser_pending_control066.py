"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from pending_control_fixture066 import FILES,PREP,STATUS,HOLD,CANCEL,GROUPQ,GROUPRESULT,GROUPCANCEL
 from pending_control066 import HOLD as HOLD_ANSWER,NONE
 files=FILES
 for name,content in files.items():(d/name).parent.mkdir(parents=True,exist_ok=True);(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(PREP,"Przygotowałem ograniczoną poprawkę","pendingcontrol066-patch.png")
   send(STATUS,"Poprawka: Price.py","pendingcontrol066-status.png")
   send(HOLD,HOLD_ANSWER,"pendingcontrol066-hold.png")
   send(CANCEL,"Odrzuciłem oczekującą propozycję: Poprawka: Price.py","pendingcontrol066-cancel.png")
   send(STATUS,"Nie ma bieżących oczekujących propozycji","pendingcontrol066-empty.png")
   send(GROUPQ,GROUPRESULT,"pendingcontrol066-group.png")
   send("Odrzuć poprawkę",NONE,"pendingcontrol066-wrong-type.png")
   send(STATUS,"Grupa poprawek: 2 plików","pendingcontrol066-group-status.png")
   send(GROUPCANCEL,"Odrzuciłem oczekującą propozycję: Grupa poprawek","pendingcontrol066-group-discard.png")
   send(STATUS,"Nie ma bieżących oczekujących propozycji","pendingcontrol066-final.png")
   assert {n:(d/n).read_bytes() for n in files}==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual local pending patch/group review, pause, context-based cancel, mismatched type held; originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
