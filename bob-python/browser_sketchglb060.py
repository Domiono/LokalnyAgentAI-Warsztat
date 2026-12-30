"""Actual desktop chat: compose original sketch without model, verify revision and PNG."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,preview=True):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    if preview:
     image=last.locator('img').first;expect(image).to_be_visible();image.scroll_into_view_if_needed();assert image.evaluate("(e)=>e.complete && e.naturalWidth>100")
    page.screenshot(path=str(ROOT/name))
   send("Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm","Części: podstawa.","sketchglb060-base.png")
   send("Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa","Części: podstawa, slupek.","sketchglb060-stem.png")
   send("Dodaj do szkicu 3D prostopadłościan uchwyt 12x5x3 cm na części slupek","Części: podstawa, slupek, uchwyt.","sketchglb060-complete.png")
   send("Zmień materiał części podstawa szkicu 3D na drewno","Zmieniono materiał części podstawa na drewno","sketchglb060-wood.png")
   send("Zmień kolor części uchwyt szkicu 3D na #964B20","Zmieniono kolor części uchwyt na #964B20","sketchglb060-color.png")
   last=page.locator("#chat-history .bubble").last
   export=last.get_by_role("button",name="Zapisz szkic jako GLB")
   expect(export).to_be_visible();export.click()
   download=last.get_by_role("link",name="Pobierz GLB szkicu");expect(download).to_be_visible()
   page.screenshot(path=str(ROOT/"sketchglb060-export.png"))
   with page.expect_download() as downloaded:download.click()
   target=ROOT/"sketchglb060-model.glb";downloaded.value.save_as(target)
   subprocess.run([sys.executable,str(ROOT.parent/"qa-work"/"verify_offline_glb060.py"),str(target)],check=True)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual desktop GLB download from verified local sketch, without Blender/model/network")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
