"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from config_key_fixture068 import AUDIO as FILES,CASES
 TASK="Dźwięk nie działa w tym projekcie, popraw to";EXPECTED=FILES[CASES[0][2]].replace(CASES[0][3],CASES[0][4])
 import sqlite3,contextlib
 files=FILES
 for name,content in files.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   from measurement_follow_fixture067 import FILES as MEDIA
   audio=d/"Audio.wav";audio.write_bytes(MEDIA["Dzwiek.wav"])
   send("Dźwięk nie działa w tym projekcie, tylko sprawdź","1/1 ma odczyt","configsemantichandoff068-media.png")
   send(TASK,"Nie rozpocząłem planu","configsemantichandoff068-media-hold.png")
   assert audio.read_bytes()==MEDIA["Dzwiek.wav"]
   audio.unlink()
   send(TASK+" i wyślij na GitHub","Nie rozpocząłem planu","configsemantichandoff068-mixed.png")
   send("Dźwięk nie działa w tym projekcie, tylko sprawdź","zachowując obecną wartość","configsemantichandoff068-readonly.png")
   send(TASK,"Istniejący schemat","configsemantichandoff068-proposal.png")
   expect(page.locator("#chat-history .bubble").last).to_contain_text("wyłącznie nazwy")
   assert original=={name:(d/name).read_bytes() for name in files}
   (d/"audio.schema.json").write_bytes(FILES["audio.schema.json"].replace(b'"volume":{"type":"number"}',b'"volume":{"type":"string"}'))
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#status")).to_contain_text("Konfiguracja, schemat lub zakres projektu zmieniły się")
   assert (d/"audio.json").read_bytes()==FILES["audio.json"]
   page.screenshot(path=str(ROOT/"configsemantichandoff068-stale.png"))
   (d/"audio.schema.json").write_bytes(FILES["audio.schema.json"])
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Zapisano audio.json")
   assert (d/"audio.json").read_bytes()==EXPECTED and (d/"audio_loader.py").read_bytes()==FILES["audio_loader.py"]
   assert (d/"audio.schema.json").read_bytes()==FILES["audio.schema.json"]
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual media takes priority; mixed holds; scoped natural config diagnosis/repair with schema, stale hold, exact original value")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
