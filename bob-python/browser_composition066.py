"""Actual Windows browser chat, independent model archive geometry verification."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from composition_model_fixture066 import Q,BAD,EXPECTED,verify
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send(Q,EXPECTED,"composition066-board.png")
   expect(last.locator("img").first).to_be_visible()
   link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
   with page.expect_download() as downloaded:link.click()
   path=ROOT/"composition066-actual.zip";downloaded.value.save_as(path);verify(path.read_bytes())
   last=send(BAD,"Nie utworzyłem modelu z układu","composition066-held.png")
   expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   recipes=[json.loads(f.read_text(encoding="utf-8")) for f in (d/"LocalAgent"/"creative-jobs").glob("*/recipe.json")]
   assert len(recipes)==1 and recipes[0]==verify(path.read_bytes())
   last=send("Pokaz szkic 3D z przodu","Szkic 3D z przodu","composition066-front.png");expect(last.locator("img").first).to_be_visible()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: original grouped composition model, exact GLB position and colors, editable recipe, rejected unsupported stack")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
