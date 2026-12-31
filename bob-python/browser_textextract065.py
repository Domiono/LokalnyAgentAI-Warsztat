"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from text_extract_fixture065 import ASCII_SOURCE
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
   send("Stresc ten tekst w 2 zdaniach","Nie ma aktualnego tekstu","textextract065-no-prior.png")
   send("Tekst do redakcji: "+ASCII_SOURCE,ASCII_SOURCE,"textextract065-source.png")
   last=send("Stresc ten tekst w 2 zdaniach","2 wybranych oryginalnych zdań","textextract065-summary.png")
   bullets=[x[2:] for x in last.inner_text().splitlines() if x.startswith("• ")]
   assert len(bullets)==2 and all(x in ASCII_SOURCE for x in bullets),bullets
   last=send("Wybierz zdania o silnikach elektrycznych z tekstu","2 wybranych oryginalnych zdań","textextract065-topic.png")
   assert "Silniki elektryczne wykorzystuja energie." in last.inner_text() and "Silniki elektryczne wymagaja akumulatora." in last.inner_text()
   assert "Dom ma okna." not in last.inner_text()
   send("Pokaz zdania o pogodzie z tekstu","Nie znalazłem jednoznacznych zdań","textextract065-held.png")
   send('W tekscie zamien "Dom" na "Budynek"',ASCII_SOURCE.replace("Dom","Budynek"),"textextract065-preserved.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: model-free exact sentence extract, keyword topic, absent topic held and full source preserved for later edit")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
