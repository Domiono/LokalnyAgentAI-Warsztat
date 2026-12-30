"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'app.py':'name = "public"\napi_key = "SYNTHETIC-DEMO-NOT-A-KEY"\n# password = "ignore"\nsecret_key = os.getenv("EXAMPLE")\npassword = "SYNTHETIC-NOT-A-PASSWORD"\n','clean.py':'name = "public"\nsecret_key = os.getenv("EXAMPLE")\n'}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź dane dostępowe w pliku app.py","Kandydaci jawnych danych dostępowych: 2.","credential055-good.png")
   body=last.inner_text();assert "wiersz 2:" in body and "wiersz 5:" in body and all(x not in body for x in ("SYNTHETIC","ignore","EXAMPLE","wiersz 3:","wiersz 4:"))
   send("Sprawdź dane dostępowe w pliku clean.py","Kandydaci jawnych danych dostępowych: 0.","credential055-clean.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: local literal credential-like candidates, line numbers only and synthetic values never shown, unchanged files")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
