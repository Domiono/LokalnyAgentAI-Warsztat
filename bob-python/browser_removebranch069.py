"""Actual Windows native chat multi-turn creation, constraint edit, repeated/stale guard."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from remove_branch_fixture069 import *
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
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/("removebranch069-"+label+".png")));return last
   def save(last,label):
    link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible();expect(last.locator("img").first).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("removebranch069-"+label+".zip");downloaded.value.save_as(target);return target.read_bytes()
   def create(q,label):return save(send(q,"Utworzyłem własny model 3D" if q==SECOND else "Utworzyłem lokalny model 3D z więzów",label),label)
   def edit(q,old,label):
    out=save(send(q,"Odłączyłem z modelu zespół",label),label);verify(old,out,label);return out
   def held(q,name):
    last=send(q,"Nie odłączyłem zespołu",name);expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   def deep(label):
    create(TABLE,label+"-base");send(OFFSET,"Dodałem",label+"-offset");send(UP,"Dodałem",label+"-up");return save(send(ROW,"Dodałem",label+"-row"),label+"-row")
   edit(DEEP,deep("deep-before"),"deep");held(DEEP,"repeat")
   edit(EDIT,create(SECOND,"offset-before"),"offset")
   create(STAND,"shared-before");held(SHARED,"shared")
   create(SECOND,"all-before");held(ALL,"all")
   create(SECOND,"leaf-before");held(LEAF,"leaf")
   create(SECOND,"stale-before");send("Oblicz 2+3","5","unrelated");held(EDIT,"stale")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual removed subassemblies, retained UV/geometry/materials and all holds")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
