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
   ptext="Silniki elektryczne sa ciche.";qtext="Silniki elektryczne wymagaja baterii."
   send("Wrocmy do tematu silnikow elektrycznych","Nie widzę pasującej zwykłej rozmowy","topicrecall065-missing.png")
   send("Tekst do redakcji: "+ptext,ptext,"topicrecall065-first.png")
   send("Tekst do redakcji: "+qtext,qtext,"topicrecall065-second.png")
   send("Tekst do redakcji: Ogrod ma kwiaty.","Ogrod ma kwiaty.","topicrecall065-unrelated.png")
   last=send("Przypomnij rozmowe o silnikach elektrycznych","kilka rozmów","topicrecall065-choice.png")
   assert ptext in last.inner_text() and qtext in last.inner_text()
   last=send("2",ptext,"topicrecall065-selected.png")
   assert qtext not in last.inner_text() and "Przywołana wcześniejsza rozmowa" in last.inner_text()
   send("Otworz przypomniany tekst",ptext,"topicrecall065-open.png")
   send('W tekscie zamien "ciche" na "spokojne"',ptext.replace("ciche","spokojne"),"topicrecall065-edit.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: exact topic recall, explicit ambiguous choice and restored text revision")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
