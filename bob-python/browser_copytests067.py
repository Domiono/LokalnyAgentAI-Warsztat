"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from copy_tests_fixture067 import *
 (d/"cost.py").write_bytes(FIXED);(d/"total.py").write_bytes(DEST_FIXED)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(SAVE,"Zaliczone 3/3","copytests067-source.png")
   send(COPY_TESTS,"3 nowych, 0","copytests067-copy.png")
   send(COPY_TESTS,"0 nowych, 3","copytests067-identical.png")
   assert (d/"cost.py").read_bytes()==FIXED and (d/"total.py").read_bytes()==DEST_FIXED
   page.goto("about:blank");page.goto(url)
   send(TEST_TARGET,"Zaliczone 3/3","copytests067-persist.png")
   (d/"total.py").write_bytes(DEST)
   send(TEST_TARGET,"Wcześniej działały, teraz zawodzą: 3","copytests067-regression.png")
   send(COPY_TESTS,"Nie skopiowałem sprawdzonych testów","copytests067-hold.png")
   assert (d/"cost.py").read_bytes()==FIXED and (d/"total.py").read_bytes()==DEST
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: verified equivalent function test reuse, no source changes, regression after reload and incompatible copy held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
