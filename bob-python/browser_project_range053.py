"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 data="\n".join(f"# line {i}" if i!=103 else 'api_key = "synthetic_TEST_ONLY"' for i in range(1,151))+"\n";file=d/"main.py";file.write_text(data)
 original=file.read_bytes()
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Pokaż wiersze 100–105 w pliku main.py","105: # line 105","projectrange053-read.png")
   body=last.inner_text();assert "100: # line 100" in body and "103: [ukryto" in body and "synthetic_TEST_ONLY" not in body and "99: # line 99" not in body and "106: # line 106" not in body
   send("Pokaż wiersz 151 w pliku main.py","ma 150 wierszy","projectrange053-eof.png")
   send("Pokaż wiersze 1-41 w pliku main.py","do 40 wierszy","projectrange053-held.png")
   assert file.read_bytes()==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: explicit line range beyond 40, original line numbers, secret scrub, EOF and range bound, file unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
