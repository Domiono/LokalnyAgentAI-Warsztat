"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={"a.py":'def Move():\n    token = "synthetic_TEST_ONLY"\n    return 3\ndef Move():\n    return 4\n',"b.gd":"static func Move():\n\tpass\n"}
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
   send("Gdzie jest funkcja Move w projekcie?","Kandydaci deklaracji funkcji Move: 3","symbolpreview054-found.png")
   send("Pokaż tę funkcję","Wybierz numer","symbolpreview054-ambiguous.png")
   last=send("Pokaż funkcję nr 1","Podgląd deklaracji nr 1: a.py:1","symbolpreview054-first.png")
   body=last.inner_text();assert "return 3" in body and "ukryto wiersz" in body and "synthetic_TEST_ONLY" not in body and "return 4" not in body,body
   last=send("Pokaż funkcję nr 2","Podgląd deklaracji nr 2: a.py:4","symbolpreview054-second.png")
   assert "return 4" in last.inner_text() and "return 3" not in last.inner_text()
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"a.py").write_bytes(original["a.py"]+b"# changed\n")
   send("Pokaż funkcję nr 1","Plik zmienił się od wyszukiwania","symbolpreview054-stale.png")
   send("Pokaż funkcję nr 3","Podgląd deklaracji nr 3: b.gd:1","symbolpreview054-third.png")
   assert (d/"b.gd").read_bytes()==original["b.gd"]
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: numbered declaration preview, ambiguity, redaction, stale bytes refused, no inference, original project unchanged by agent")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
