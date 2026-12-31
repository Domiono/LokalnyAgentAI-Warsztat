"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_model_save_fixture064 import Q,SAVE,SECOND,check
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
   send(SAVE,"Nie zapisałem modelu","modelsav064-no-prior.png")
   last=send(Q,"192 trójkątów","modelsav064-model.png")
   link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
   with page.expect_download() as downloaded:link.click()
   path=ROOT/"modelsav064-original.zip";downloaded.value.save_as(path)
   send(SAVE,"Zapisałem model w projekcie jako Wlasny.glb","modelsav064-saved.png")
   raw=(d/"Wlasny.glb").read_bytes();check(path.read_bytes(),raw);(ROOT/"modelsav064-result.glb").write_bytes(raw)
   send(SECOND,"192 trójkątów","modelsav064-other.png")
   send(SAVE,"Nie nadpisałem","modelsav064-duplicate.png")
   check(path.read_bytes(),(d/"Wlasny.glb").read_bytes())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: exact project-local GLB from recent model, no-prior and collision held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
