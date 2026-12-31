"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from image_diff_compact_fixture069 import files as make_files
 sys.path.insert(0,str(ROOT/"tests"));from image_diff_reference069 import compare as reference
 files,mask=make_files()
 expected_png,expected=reference(files["a.png"],files["b.png"])
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=90000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Porównaj obrazy a.png i other.png","Nie potwierdziłem porównania obrazów","imgdiffcompact069-held.png")
   last=send("Porównaj obrazy a.png i b.png",expected.split("\n")[0],"imgdiffcompact069-preview.png")
   for line in expected.split("\n"):expect(last).to_contain_text(line)
   with page.expect_download() as downloading:last.get_by_text("Zapisz mapę różnic").click()
   pth=d/"result.png";downloading.value.save_as(pth)
   result=pth.read_bytes()
   from image_palette055 import decode_opaque
   assert result==expected_png and decode_opaque(result)==(1024,1024,mask)
   (ROOT/"imgdiffcompact069-result.png").write_bytes(result)
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: exact pixel comparison and actual red difference-mask download, mismatch held, both sources unchanged")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
