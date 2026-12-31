"""Actual desktop conversation with two distinct natural prose layouts."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from multi_outline_fixture068 import CASES,verify
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,result,label):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   for name,q,h,want,voids,solid in CASES:
    last=send(q,"niezależnymi otworami na wylot" if want else "Nie utworzyłem jednej bryły z niezależnymi otworami",f"multioutline068-{name}.png")
    if want:
     expect(last.locator("img").first).to_be_visible();link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
     with page.expect_download() as downloaded:link.click()
     target=ROOT/f"multioutline068-{name}.zip";downloaded.value.save_as(target);verify(target.read_bytes(),name)
    else:
     expect(last.locator("img")).to_have_count(0);expect(last.get_by_text("Zapisz pliki (ZIP)",exact=True)).to_have_count(0)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows 3 local independent polygon goals and 3 held, actual GLB/dimensions/volume/materials, no model/GitHub")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
