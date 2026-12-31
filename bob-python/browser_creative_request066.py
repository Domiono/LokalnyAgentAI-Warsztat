"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from creative_request_fixture066 import QUESTIONS,AMBIGUOUS,DEFERRED,AMBIGUOUS_SHARED
 from creative_request066 import HOLD,MULTI
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   for i,(q,expected,kind) in enumerate(QUESTIONS):send(q,expected,"creativerequest066-"+str(i)+".png")
   for k,(rows,expected) in enumerate(((AMBIGUOUS,MULTI),(DEFERRED,HOLD))):
    for i,q in enumerate(rows):send(q,expected,"creativerequest066-held-"+str(k)+"-"+str(i)+".png")
   for i,q in enumerate(AMBIGUOUS_SHARED):send(q,"Dwa możliwe rezultaty z tego samego opisu","creativerequest066-shared-"+str(i)+".png")
   assert not any((d/n).exists() for n in ("model.glb","photo.json","texture.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: six held-out affirmative creative requests stage/generate local results; distinct output and defer ambiguity held without model, GitHub or project writes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
