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
   send(EDIT,"Nie potwierdziłem poprzedniego programu","apprev064-no-prior.png")
   send(Q,"Utworzyłem lokalny formularz HTML fakt.html","apprev064-form.png")
   f1=(d/"fakt.html").read_bytes()
   send(EDIT,"Utworzyłem poprawioną kopię programu fakt-v2.html","apprev064-form-edit.png")
   f2=(d/"fakt-v2.html").read_bytes()
   send(CALC,"Utworzyłem działający lokalnie kalkulator HTML koszt.html","apprev064-calc.png")
   c1=(d/"koszt.html").read_bytes()
   send(CE,"Utworzyłem poprawioną kopię programu koszt-v2.html","apprev064-calc-edit.png")
   c2=(d/"koszt-v2.html").read_bytes();check(f1,f2,c1,c2)
   assert (d/"fakt.html").read_bytes()==f1 and (d/"koszt.html").read_bytes()==c1
   for name,raw in zip(("fakt.html","fakt-v2.html","koszt.html","koszt-v2.html"),(f1,f2,c1,c2)):(ROOT/("apprev064-"+name)).write_bytes(raw)
   app=browser.new_page(viewport={"width":480,"height":920});app.goto((d/"koszt-v2.html").as_uri())
   for i,v in enumerate(("100","3","10")):app.locator("#field"+str(i)).fill(v)
   app.locator("#calculate").click();expect(app.locator("#result")).to_have_text("290");app.screenshot(path=str(ROOT/"apprev064-calc-works.png"))
   app.goto((d/"fakt-v2.html").as_uri());app.locator("#field0").fill("Test");app.locator("#field1").fill("2");app.locator("#add").click();expect(app.locator("#status")).to_have_text("Liczba wpisów: 1");app.close()
   send("Zmien wzor na cena plus liczba. Zapisz jako koszt.html","Nie nadpisałem","apprev064-collision.png")
   assert (d/"koszt.html").read_bytes()==c1
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual contextual program revision, new copies, old bytes retained and working revised form/calculator")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
