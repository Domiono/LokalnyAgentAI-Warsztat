"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from readonly_batch_fixture065 import Q,FILES,BAD,FOLLOW,check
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
   last=send(Q,"Wyniki planu lokalnych odczytów","readonlybatch065-combined.png")
   check(last.inner_text())
   last=send(BAD,"krok 2 nie jest obsługiwanym lokalnym odczytem","readonlybatch065-held.png")
   assert "Suma: 30" not in last.inner_text()
   last=send(FOLLOW,"300 l/h = 5 l/min.","readonlybatch065-context.png")
   assert "180 l/h = 3 l/min." in last.inner_text()
   send("A dla 600","600 l/h = 10 l/min.","readonlybatch065-follow.png")
   assert {n:(d/n).read_bytes() for n in files}==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: five-step mixed read-only plan executes actual conversions/CSV/JSON/hash/GLB; unsupported step held, follow-up context retained, original bytes unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
