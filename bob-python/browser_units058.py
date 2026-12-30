"""Actual Chromium deterministic unit conversions without model."""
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
   send("Przelicz 1,5 m na cm","1,5 m = 150 cm.","units058-length.png")
   send("Przelicz 200 bar na MPa","200 bar = 20 MPa.","units058-pressure.png")
   send("Przelicz 720 l/h na l/min","720 l/h = 12 l/min.","units058-flow.png")
   send("Przelicz 3,6 km/h na m/s","3,6 km/h = 1 m/s.","units058-speed.png")
   send("Przelicz 1000 mW na W","1000 mW = 1 W.","units058-power.png")
   send("Przelicz 1 MW na W","1 MW = 1000000 W.","units058-mega.png")
   send("Przelicz 2 kg na m","różnych wielkości","units058-held.png")
   close();browser.close()
  print("PASS actual Windows UI: SI unit conversions length, pressure, flow, speed, milli vs mega and incompatible units held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
