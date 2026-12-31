"""Actual Windows browser chat, read both ZIP archives and undo/redo."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from sketch_stack_height_fixture066 import Q,EDIT,BAD,EXPECTED,verify,unchanged
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/("sketchstack066-"+label+".png")));return last
   def save(last,label,edited):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    path=ROOT/("sketchstack066-"+label+".zip");downloaded.value.save_as(path);return verify(path.read_bytes(),edited)
   before=save(send(Q,"5 części","before"),"before",False);after=save(send(EDIT,EXPECTED,"after"),"after",True);unchanged(before,after)
   last=send(BAD,"Nie zmieniłem wysokości stosu","held");expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   send("Co sie zmienilo w szkicu 3D","przesunięto 2","diff")
   expect(send("Cofnij zmiane szkicu 3D","Cofnąłem zmianę","undo").locator("img").first).to_be_visible()
   expect(send("Ponow zmiane szkicu 3D","Ponowiłem zmianę","redo").locator("img").first).to_be_visible()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: named stack height edit, two GLB archives, exact contacts, held, undo/redo")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
