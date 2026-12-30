"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'mixed.txt':b'\xef\xbb\xbfSYNTHETIC\r\nfoo\nend','utf16.txt':b'\xff\xfe'+ 'Żółć\r'.encode('utf-16-le'),'unknown.txt':b'\xff'}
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
   last=send("Sprawdź kodowanie pliku mixed.txt","CRLF 1, LF 1, CR 0","encoding056-mixed.png")
   assert "UTF-8 z BOM" in last.inner_text() and "SYNTHETIC" not in last.inner_text() and "Mieszane zakończenia" in last.inner_text()
   send("Pokaż zakończenia wierszy w pliku utf16.txt","UTF-16 LE z BOM","encoding056-utf16.png")
   send("Sprawdź kodowanie pliku unknown.txt","Nie potwierdziłem poprawnego UTF-8","encoding056-unknown.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: encoding UTF8 BOM mixed endings, UTF16 BOM, invalid UTF8 honest, no raw text or changes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
