"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last
    try:
     expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    except Exception:
     print("UI status:",ascii(page.locator('#status').inner_text()),flush=True)
     print("Last bubble:",ascii(last.inner_text()),flush=True)
     page.screenshot(path=str(ROOT/"learning056-failure.png"))
     raise
    page.screenshot(path=str(ROOT/name));return last
   send("Czego się nauczyłeś?","maks. 50): 0.","learning056-empty.png")
   send("Stwórz teksturę cegły 256","Wygenerowałem cztery mapy materiału","learning056-generated.png")
   last=send("Pokaż doświadczenia związane z PBR","Dopasowane doświadczenia: 1","learning056-learned.png")
   assert "Sprawdzony lokalny generator: cztery mapy" in last.inner_text() and "nie trening wag modelu" in last.inner_text()
   send("Pokaż doświadczenia o samochodach","Nie mam pasujących","learning056-no-match.png")
   import sqlite3,contextlib,json
   with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
    stored=db.execute("SELECT task,lesson,evidence FROM lessons").fetchall()
   assert len(stored)==1 and json.loads(stored[0][2])["result"]=="success"
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony")
   p.communicate(timeout=20);assert p.returncode==0
   p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
   fresh=p.stdout.readline().strip().split("adres: ",1)[1]
   page.goto(fresh);expect(page.locator('#chat-send')).to_be_enabled()
   send("Czego się nauczyłeś?","maks. 50): 1.","learning056-persist.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: verified experience from real local PBR result, filter and saved memory, no model training claim")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
