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
   from sketch_assembly_fixture062 import GOOD,BAD,OVERHANG,verify
   send(GOOD,"Części: baza, lewy, prawy.","assembly062-complete.png")
   send(BAD,"Nie utworzyłem szkicu","assembly062-overlap.png",False)
   send(OVERHANG,"Nie utworzyłem szkicu","assembly062-overhang.png",False)
   recipes=[json.loads(f.read_text(encoding="utf-8")) for f in (d/"LocalAgent"/"creative-jobs").glob("*/recipe.json")]
   assert len(recipes)==1;verify(recipes[0])
   (ROOT/"assembly062-recipe.json").write_text(json.dumps(recipes[0],indent=2))
   send("Pokaż szkic 3D z przodu","Szkic 3D z przodu","assembly062-front.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: one atomic multi-part sketch, actual preview and offset geometry, collision and overhang held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
