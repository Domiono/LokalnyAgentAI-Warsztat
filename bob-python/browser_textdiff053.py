"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 a=d/"a.py";b=d/"b.py";av=b"x=1\napi_key = 'synthetic_a'\ny=2\n";bv=b"x=1\napi_key = 'synthetic_b'\nnew=3\ny=2\n";a.write_bytes(av);b.write_bytes(bv);(d/"large.py").write_text("x\n"*401)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Pokaż różnice tekstowe plików a.py i b.py","usunięte z A 1; dodane w B 2; wspólne wiersze 2","textdiff053.png")
   body=last.inner_text();assert "+ B:3: new=3" in body and "- A:2: [ukryto" in body and "synthetic_" not in body
   send("Pokaż różnice tekstowe plików large.py i b.py","400 wierszy","textdiff053-bound.png")
   assert a.read_bytes()==av and b.read_bytes()==bv
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: bounded original-line diff, held secret contents, exact counts, unchanged files")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
