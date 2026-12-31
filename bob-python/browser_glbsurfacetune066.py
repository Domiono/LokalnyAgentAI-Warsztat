"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from glb_surface_tune_fixture066 import Q,BAD,FILES,verify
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
   last=send(Q,"Zmieniłem parametry PBR","glbsurfacetune066-board.png")
   expect(last.locator("img").first).to_be_visible()
   link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
   with page.expect_download() as downloaded:link.click()
   path=ROOT/"glbsurfacetune066-actual.zip";downloaded.value.save_as(path);verify(path.read_bytes())
   last=send(BAD,"Nie zmieniłem parametrów materiału GLB","glbsurfacetune066-held.png")
   expect(last.locator("img")).to_have_count(0)
   expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   last=send(Q.replace("prop.glb","duplicate.glb"),"Nie zmieniłem parametrów materiału GLB","glbsurfacetune066-duplicate.png")
   expect(last.locator("img")).to_have_count(0)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual named PBR factors changed, exact remaining GLB, source unchanged, missing/duplicate material held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
