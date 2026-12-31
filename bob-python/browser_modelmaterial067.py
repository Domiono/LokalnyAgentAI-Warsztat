"""Actual desktop exact Polish material follow-ups, no source workspace/repo/model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from model_material_fixture067 import BASE,Q,Q2,TABLE,TABLE2,BAD,EDIT_METAL,EDIT_WOOD,STALE,verify
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,result,label):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/f"modelmaterial067-{label}.png"));return last
   def save(last,label):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/f"modelmaterial067-{label}.zip";downloaded.value.save_as(target);return target.read_bytes()
   base=save(send(BASE,"Utworzyłem rzeczywisty GLB lokalnie","original"),"original")
   for i,q in enumerate((Q,Q2),1):
    last=send(q,"drewno we wszystkich 8 częściach",f"chair{i}");expect(last).to_contain_text("Zachowałem dokładne wymiary");new=save(last,f"chair{i}");verify(new,"chair",base);base=new
   mid=save(send(EDIT_METAL,"metal we wszystkich 8 częściach","chair-metal"),"chair-metal");verify(mid,"chair_metal",base)
   new=save(send(EDIT_WOOD,"drewno we wszystkich 8 częściach","chair-edit-wood"),"chair-edit-wood");verify(new,"chair",mid)
   send("Ile to 2+2?","4","unrelated")
   for q in (STALE,"Zmien krzeslo na drewniane"):
    held=send(q,"Nie potwierdziłem aktualnego modelu","stale");expect(held.locator("img")).to_have_count(0)
   base=save(send(TABLE,"Materiał główny: metal","table1"),"table1");verify(base,"table_metal")
   new=save(send(TABLE2,"Materiał główny: drewno","table2"),"table2");verify(new,"table_wood",base)
   held=send(BAD,"Nie zmieniłem materiału modelu","held");expect(held.locator("img")).to_have_count(0)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual exact two chair phrases, whole wood, unchanged prior geometry and two scoped wood/metal mixes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
