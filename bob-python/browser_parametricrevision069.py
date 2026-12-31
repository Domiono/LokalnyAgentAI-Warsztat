"""Actual desktop multi-family parametric edits, preserve old artifact bytes."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from parametric_revision_fixture069 import *
ROOT=Path(__file__).parent.resolve()
ANS={"box":"Utworzyłem otwarty pojemnik","arch":"Utworzyłem łuk półkolisty","helix":"Utworzyłem spiralną pochylnię","elbow":"Utworzyłem zakrzywiony kanał","loft":"Utworzyłem pustą bryłę","panel":"Utworzyłem płytę perforowaną"}
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,result,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("parametricrevision069-"+label+".png")));return last
   def save(last,label):
    link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible();expect(last.locator("img").first).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("parametricrevision069-"+label+".zip");downloaded.value.save_as(target);return target.read_bytes()
   def create(q,kind,label):return save(send(q,ANS[kind],label),label)
   def held(q,label):
    last=send(q,"Nie zmieniłem wymiaru",label);expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   for case in CASES:
    label,source,q,kind,*_=case
    if source:old=create(source,kind,label+"-before")
    new=save(send(q,"Zmieniłem tylko wskazany parametr modelu",label),label);verify(old,new,case);old=new
   create(panel.Q1,"panel","margin-before");held("Zmień średnicę otworów na 19 cm","margin")
   create(arch.Q1,"arch","incompatible-before");held(BAD_INCOMPATIBLE,"incompatible")
   create(box.Q1,"box","invalid-before");held(BAD_RADIUS,"invalid")
   create(box.Q1,"box","stale-before");send("Oblicz 2+3","5","unrelated");held(BAD_STALE,"stale")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows nine actual parameter edits, six geometry families and hold guards")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
