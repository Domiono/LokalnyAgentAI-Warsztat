"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from alpha_fixture056 import ALPHA
 files={"alpha.png":ALPHA,"bad.png":ALPHA[:-12],"rgb.png":__import__("base64").b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAABCAIAAAB7QOjdAAAAD0lEQVR4nGNgZGJmYWUDAAA/ABYhutRUAAAAAElFTkSuQmCC")}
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
   send("Zestaw obrazy alpha.png i bad.png obok siebie","Nie przygotowałem zestawienia","board056-held.png")
   last=send("Zestaw obrazy alpha.png i rgb.png obok siebie","Zestawienie PNG 18 × 8","board056-preview.png")
   with page.expect_download() as downloading:last.get_by_text("Zapisz porównanie PNG").click()
   pth=d/"result.png";downloading.value.save_as(pth)
   result=pth.read_bytes()
   from png_alpha056 import decode
   w,h,ch,pix,_,_=decode(result);original_pixels=decode(ALPHA)[3]
   assert (w,h,ch)==(18,8,4) and pix==b"".join(original_pixels[y*32:(y+1)*32]+b"\0"*32+(bytes([1,2,3,255,4,5,6,255]) if y==0 else b"\0"*8) for y in range(8))
   (ROOT/"board056-result.png").write_bytes(result)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: comparison board separate downloaded RGBA exact samples, malformed held, source unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
