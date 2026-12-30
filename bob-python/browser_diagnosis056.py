"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'settings.json':'{\n"x":1, "x":2,\n"api_key": "SYNTHETIC-DEMO-NOT-A-KEY"\n}','invalid.json':'{\n"x":}','player.gd':'extends Node\nfunc move():\n\tpass\nfunc move():\n\tpass\n','code.py':'def test(:\n pass'}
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
   last=send("Dlaczego plik settings.json nie działa?","Powtórzone klucze: 1.","diagnosis056-duplicate.png")
   assert "Kandydaci jawnych danych dostępowych: 1." in last.inner_text() and "SYNTHETIC" not in last.inner_text()
   send("Co jest nie tak w pliku invalid.json?","Błąd składni JSON: wiersz 2","diagnosis056-invalid.png")
   send("Czemu player.gd nie działa?","Powtórzone nazwy funkcji najwyższego poziomu: 1.","diagnosis056-gd.png")
   send("Co jest nie tak z plikiem code.py?","Błąd składni Python: wiersz 1","diagnosis056-py.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: natural local diagnosis JSON duplicate/invalid, GDScript duplicate, Python syntax, no source values or writes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
