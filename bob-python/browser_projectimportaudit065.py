"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from project_import_fixture065 import TASK,FILES
 for k,v in FILES.items():
  f=d/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v.encode())
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send(TASK,"braki w widocznym pakiecie: 3","projectimportaudit065.png")
   for expected in ("main.py:2","src/srcpkg/panel.py:1","pkg/sub/worker.py:1","niepotwierdzone zewnętrzne lub inne: 1","niejednoznaczne: 1"):assert expected in last.inner_text(),last.inner_text()
   assert all((d/k).read_bytes()==v.encode("utf-8") for k,v in FILES.items())
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: internal Python import audit, 3 missing local paths with exact lines, unknown external and ambiguous package held, sources unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
