"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from form_app_fixture064 import Q,BAD,EXPECTED,check,CSV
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
   send(Q,EXPECTED,"formapp064-created.png")
   f=d/"dane.html";raw=f.read_bytes();print(check(raw));(ROOT/"formapp064-result.html").write_bytes(raw)
   app=browser.new_page(viewport={"width":480,"height":920});app.goto(f.as_uri())
   for i,v in enumerate(("=2+2","-2,5","2026-12-30")):app.locator("#field"+str(i)).fill(v)
   app.locator("#add").click();expect(app.locator("#status")).to_have_text("Liczba wpisów: 1")
   expect(app.locator("#rows td").first).to_have_text("=2+2")
   app.screenshot(path=str(ROOT/"formapp064-working.png"))
   with app.expect_download() as downloaded:app.locator("#export").click()
   dest=ROOT/"formapp064-data.csv";downloaded.value.save_as(dest);assert dest.read_bytes()==CSV.encode("utf-8")
   app.close()
   send(Q,"Nie nadpisałem","formapp064-duplicate.png")
   send(BAD,"Nie utworzyłem formularza","formapp064-invalid.png")
   assert f.read_bytes()==raw and not (d/"zly.html").exists()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual generated functional data entry form, CSV output verified, duplicate and invalid held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
