"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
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
   send("Ile to 0,1+0,2?","= 0,3","chatcalc065-decimal.png")
   send("Oblicz (10+2)*3","= 36","chatcalc065-precedence.png")
   send("Ile wynosi 1/3?","dokładnie 1/3","chatcalc065-rational.png")
   send("Ile wynosi 8,5 procent z 4000 zl?","8,5% z 4000 zł = 340 zł","chatcalc065-percent.png")
   send("A przy 5800 zl?","8,5% z 5800 zł = 493 zł","chatcalc065-followbase.png")
   send("A gdy 10 procent?","10% z 5800 zł = 580 zł","chatcalc065-followrate.png")
   send("Oblicz 1/0","Nie obliczyłem wyniku","chatcalc065-invalid.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: exact decimal arithmetic with precedence, rational output, percentage followups and invalid operation held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
