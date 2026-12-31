"""Actual Windows UI: prepare bundle, import same bundle, actual trusted Blender image."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
from lod_fixture067 import Q,LOW,LOAD,BAD,INVALID,FILES,verify_bundle,verify_result,tamper
engine=os.environ["BOB_QA_BLENDER"]
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,data in FILES.items():(d/name).write_bytes(data)
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/("lod067-"+label+".png")));return last
   def save(last,label):
    expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    path=ROOT/("lod067-"+label+".zip");downloaded.value.save_as(path);return path.read_bytes()
   raw=save(send(Q,"geometrię oryginału","bundle"),"bundle")
   r=verify_bundle(raw)
   (d/"lod.zip").write_bytes(raw);(d/"invalid.zip").write_bytes(tamper(raw))
   held=send(BAD,"Nie przygotowałem LOD","held-model");expect(held.locator("img")).to_have_count(0)
   held=send(INVALID,"Nie przygotowałem LOD","held-bundle");expect(held.locator("img")).to_have_count(0)
   last=send(LOAD,"geometrię oryginału","import");second=save(last,"import");assert verify_bundle(second)==r
   # Only now supply explicitly chosen trusted engine and approve.
   last.get_by_label("Zaufany Blender do uproszczenia LOD",exact=True).fill(engine)
   last.get_by_text("Uprość model LOD lokalnie",exact=True).click()
   final=page.locator('#chat-history .bubble').last;expect(final).to_contain_text("Blender uprościł siatkę",timeout=300000);expect(page.locator('#chat-send')).to_be_enabled(timeout=300000)
   page.screenshot(path=str(ROOT/"lod067-result.png"));result=save(final,"result");verify_result(result)
   low=send(LOW,"geometrię oryginału","low")
   low.get_by_label("Zaufany Blender do uproszczenia LOD",exact=True).fill(engine)
   low.get_by_text("Uprość model LOD lokalnie",exact=True).click()
   held=page.locator('#chat-history .bubble').last;expect(held).to_contain_text("Blender nie potwierdził tolerancji",timeout=300000);expect(held.locator("img")).to_have_count(0)
   for name,data in FILES.items():assert (d/name).read_bytes()==data
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual portable LOD, real simplification and measured UV/surface, exact material and rejected excessive simplification")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
