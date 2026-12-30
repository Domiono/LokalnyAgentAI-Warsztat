"""Actual Chromium public code range continuation without model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 def launch():
  p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  return p,p.stdout.readline().strip().split("adres: ",1)[1]
 p,url=launch()
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   def close():
    page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");p.communicate(timeout=20);assert p.returncode==0
   send("Pokaż kolejne wiersze","Najpierw odczytaj zakres publicznego kodu","githubnext058-noanchor.png")
   last=send("Pokaż kod z repozytorium godotengine/godot plik core/math/vector2.h wiersze 1-4","Publiczny odczyt kodu godotengine/godot/core/math/vector2.h, blob","githubnext058-code.png");import re;sha=re.search(r'blob ([0-9a-f]{12})',last.inner_text()).group(1);assert "4: " in last.inner_text()
   last=send("Pokaż kolejne wiersze","blob "+sha,"githubnext058-next.png");assert "5: " in last.inner_text() and "8: " in last.inner_text() and "1: /" not in last.inner_text()
   send("Jaki dzień tygodnia 2026-12-30?","środa","githubnext058-unrelated.png")
   send("Kolejne wiersze","Najpierw odczytaj zakres publicznego kodu","githubnext058-stale.png")
   close();browser.close()
  print("PASS actual Windows UI: natural next code range for the same verified public Git blob; no anchor and stale held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
