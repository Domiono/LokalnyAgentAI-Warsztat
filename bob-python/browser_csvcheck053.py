"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 data='name;name;\r\n"synthetic;one";"contains\nnewline";value\r\nfoo;bar\r\n';file=d/"table.csv";file.write_bytes(data.encode())
 original=file.read_bytes()
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Sprawdź strukturę CSV w pliku table.csv","rekordy o innej liczbie kolumn 1","csvcheck053.png")
   body=last.inner_text();assert "separator średnik" in body and "kolumny 3" in body and "rekordy danych 2" in body and "powtórzone nagłówki 1" in body and "puste nagłówki 1" in body and "synthetic" not in body and "newline" not in body
   send("Sprawdź strukturę CSV w pliku ../private.csv","Nie potwierdziłem struktury CSV","csvcheck053-held.png")
   assert file.read_bytes()==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: quoted multiline CSV records, header and width counts, no values, traversal held, unchanged bytes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
