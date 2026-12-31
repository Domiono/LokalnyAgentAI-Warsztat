"""Actual Windows native chat creation and exact named part/group material changes."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from part_material_fixture069 import *
from model_material_fixture067 import Q as OLD,verify as verify_old
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,result,label):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("partmaterial069-"+label+".png")));return last
   def save(last,label):
    link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible();expect(last.locator("img").first).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("partmaterial069-"+label+".zip");downloaded.value.save_as(target);return target.read_bytes()
   def create(q,label):return save(send(q,"Utworzyłem lokalny model 3D z więzów",label),label)
   def edit(q,old,label):
    data=save(send(q,"Zmieniłem materiał lub kolor tylko wskazanych części",label),label);verify(old,data,label);return data
   def held(q,name):
    last=send(q,"Nie zmieniłem materiału wybranej części",name);expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   wood=edit(WOOD,create(STAND,"stand-before"),"wood");color=edit(COLOR,wood,"color");edit(STONE,color,"stone");edit(LEGS,create(TABLE,"table-before"),"legs")
   create(STAND,"unknown-before");held(UNKNOWN,"unknown");create(STAND,"same-before");held(SAME,"same")
   create(STAND,"stale-before");send("Oblicz 2+3","5","unrelated");held(STALE,"stale")
   verify_old(save(send(OLD,"drewno we wszystkich 8 częściach","legacy"),"legacy"),"chair_default")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual named part/group material and color, all geometry and untouched image bytes preserved, stale/unknown held, old preset route retained")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
