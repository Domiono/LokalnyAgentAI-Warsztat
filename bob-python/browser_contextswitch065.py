"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from local_app_revision_fixture064 import Q,EDIT,CALC,CE,BAD,check
 FILES={}
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(CALC,"Utworzyłem działający lokalnie kalkulator HTML koszt.html","contextswitch065-calc.png")
   original=(d/"koszt.html").read_bytes()
   send(Q,"Utworzyłem lokalny formularz HTML fakt.html","contextswitch065-form.png")
   form=(d/"fakt.html").read_bytes()
   send("Wroc do programu","Wybierz zapisany program po nazwie","contextswitch065-ambiguous.png")
   send("Wroc do programu koszt.html","Wróciłem do programu koszt.html","contextswitch065-resume.png")
   send(CE,"Utworzyłem poprawioną kopię programu koszt-v2.html","contextswitch065-edit.png")
   edited=(d/"koszt-v2.html").read_bytes()
   assert (d/"fakt.html").read_bytes()==form and (d/"koszt.html").read_bytes()==original
   for name,raw in (("koszt.html",original),("koszt-v2.html",edited),("fakt.html",form)):(ROOT/("contextswitch065-"+name)).write_bytes(raw)
   app=browser.new_page(viewport={"width":480,"height":920});app.goto((d/"koszt-v2.html").as_uri())
   for i,v in enumerate(("100","3","10")):app.locator("#field"+str(i)).fill(v)
   app.locator("#calculate").click();expect(app.locator("#result")).to_have_text("290");app.screenshot(path=str(ROOT/"contextswitch065-works.png"));app.close()
   (d/"fakt.html").write_bytes(b"edited")
   send("Wroc do ostatniego formularza","Nie wróciłem do programu","contextswitch065-stale.png")
   assert (d/"fakt.html").read_bytes()==b"edited"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: named earlier program restored after interleaving, ambiguity and stale source held, actual revised calculator 290")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
