"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from creative_choice_fixture066 import SHARED,IMAGE,MATERIAL,UNKNOWN,INDEPENDENT,FILENAME
 from creative_choice066 import UNSUPPORTED
 from creative_request066 import MULTI
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SHARED,"Dwa możliwe rezultaty z tego samego opisu","creativechoice066-shared.png")
   last=send("model 3D","Krzesło 3D z oparciem","creativechoice066-model.png");expect(last.locator("img").first).to_be_visible()
   send(IMAGE,"1. obraz, 2. model 3D","creativechoice066-image-question.png")
   send("1","Przygotowałem lokalny opis obrazu","creativechoice066-image.png")
   send(MATERIAL,"1. tekstura PBR, 2. obraz","creativechoice066-material-question.png")
   send("oba","Najpierw wybierz jeden rezultat","creativechoice066-both-held.png")
   send("tekstura","256×256","creativechoice066-material.png")
   send(UNKNOWN,"Dwa możliwe rezultaty","creativechoice066-unknown.png")
   send("model",UNSUPPORTED,"creativechoice066-unsupported.png")
   send("obraz","Przygotowałem lokalny opis obrazu","creativechoice066-retry.png")
   send(INDEPENDENT,MULTI,"creativechoice066-independent-held.png")
   send(FILENAME,MULTI,"creativechoice066-existing-file-held.png")
   assert not any((d/n).exists() for n in ("model.glb","photo.json","texture.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual shared-subject clarification and short choices, local chair preview/photo recipe/PBR, unsupported/independent/existing-file held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
