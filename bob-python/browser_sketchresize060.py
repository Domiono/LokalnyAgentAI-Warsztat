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
   send("Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm","Części: podstawa.","sketchresize060-base.png")
   send("Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa","Części: podstawa, slupek.","sketchresize060-stem.png")
   send("Dodaj do szkicu 3D prostopadłościan uchwyt 12x5x3 cm na części slupek","Części: podstawa, slupek, uchwyt.","sketchresize060-complete.png")
   send("Zmień wymiary części uchwyt szkicu 3D na 16x5x4 cm","16 × 5 × 4 cm","sketchresize060-sized.png")
   recipes=[json.loads(f.read_text(encoding="utf-8")) for f in (d/"LocalAgent"/"creative-jobs").glob("*/recipe.json")]
   assert len(recipes)==4
   small=next(r for r in recipes if len(r["parts"])==3 and abs(r["parts"][2]["size"][0]-.12)<1e-8)
   large=next(r for r in recipes if len(r["parts"])==3 and abs(r["parts"][2]["size"][0]-.16)<1e-8)
   assert small["parts"][:2]==large["parts"][:2] and small["materials"]==large["materials"]
   assert abs(large["parts"][2]["position"][2]-large["parts"][2]["size"][2]/2-.27)<1e-8
   (ROOT/"sketchresize060-recipe.json").write_text(json.dumps({"before":small,"after":large},indent=2))
   send("Zmień wymiary części slupek szkicu 3D na 3x3x15 cm","Nie zmieniłem części","sketchresize060-supported.png",False)
   send("Cofnij zmianę szkicu 3D","Cofnąłem zmianę","sketchresize060-undo.png")
   send("Ponów zmianę szkicu 3D","Ponowiłem zmianę","sketchresize060-redo.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual desktop UI: named part resized, stable contact, other parts unchanged, load-bearing edit held, undo/redo")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
