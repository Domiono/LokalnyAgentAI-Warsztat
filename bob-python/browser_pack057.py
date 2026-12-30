"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from pack_fixture057 import FILES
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
   send("Spakuj mapy PBR AO ao.png roughness rough.png metallic bad.png","Nie spakowałem map PBR","pack057-held.png")
   last=send("Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png","R = AO, G = roughness, B = metallic","pack057-preview.png")
   with page.expect_download() as downloading:last.get_by_text("Zapisz kopię PNG").click()
   pth=d/"result.png";downloading.value.save_as(pth)
   result=pth.read_bytes()
   from png_alpha056 import decode
   w,h,ch,pix,_,_=decode(result)
   assert (w,h,ch)==(8,8,3) and pix==bytes(c for y in range(8) for x in range(8) for c in (20+x,90+y,(x*17+y*3)%256))
   (ROOT/"pack057-result.png").write_bytes(result)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: PBR packed RGB exact channel bytes, mismatched dimensions held, sources unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
