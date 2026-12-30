"""Actual Chromium Gregorian calendar chat without model."""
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
   send("Ile dni od 28.02.2024 do 01.03.2024?","2 dni","calendar058-difference.png")
   send("Ile dni między 2024-03-01 a 2024-02-28?","-2 dni","calendar058-negative.png")
   send("Jaki dzień tygodnia 2026-12-30?","środa","calendar058-weekday.png")
   send("Jaka data 1 dzień po 2024-02-28?","2024-02-29 (czwartek)","calendar058-leap.png")
   send("Jaka data 1 dzień przed 2025-01-01?","2024-12-31 (wtorek)","calendar058-year.png")
   send("Ile dni od 2025-02-29 do 2025-03-01?","Nieprawidłowa data kalendarzowa","calendar058-invalid.png")
   close();browser.close()
  print("PASS actual Windows UI: Gregorian calendar arithmetic, leap boundary, signed day difference and invalid held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
