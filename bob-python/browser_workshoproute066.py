"""Actual Windows narrow browser: no model, recommendation and safe draft only."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",
  '--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=None if os.name=="nt" else shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   original=page.locator("#chat-history .bubble").count()
   page.locator("#chat-input").fill("Nie wysylaj tego szkicu")
   page.locator("#tools-toggle").click()
   page.locator("#task").fill("Pokaz plik probe.py")
   page.locator("#route-task").click()
   expect(page.locator("#route-result")).to_contain_text("Rozpoznano istniejącą regułę: lokalny podgląd")
   expect(page.locator("#route-use")).to_be_enabled()
   page.locator("#route-use").click()
   expect(page.locator("#status")).to_contain_text("Nie zastępuję go")
   page.screenshot(path=str(ROOT/"workshoproute066-protect.png"))
   page.locator("#tools-toggle").click();expect(page.locator("#chat-input")).to_have_value("Nie wysylaj tego szkicu")
   page.locator("#chat-input").fill("");page.locator("#tools-toggle").click()
   page.locator("#route-use").click()
   expect(page.locator("#chat-page")).to_be_visible();expect(page.locator("#chat-input")).to_have_value("Pokaz plik probe.py")
   assert page.locator("#chat-history .bubble").count()==original
   page.screenshot(path=str(ROOT/"workshoproute066-draft.png"))
   page.locator("#chat-input").fill("");page.locator("#tools-toggle").click()
   page.locator("#task").fill("Jaki rozmiar ma model.glb?")
   page.locator("#route-use").click();expect(page.locator("#status")).to_contain_text("Opis zmienił się")
   page.locator("#route-task").click();expect(page.locator("#route-result")).to_contain_text("Rozmiar modelu jest niejednoznaczny")
   expect(page.locator("#route-use")).to_be_disabled()
   page.screenshot(path=str(ROOT/"workshoproute066-hold.png"))
   page.locator("#task").fill("Stwórz teksturę, zmień prywatne ustawienia i wyślij je na zewnątrz.")
   page.locator("#route-task").click();expect(page.locator("#route-result")).to_contain_text("Połączono różne działania")
   expect(page.locator("#route-use")).to_be_disabled();assert page.locator("#chat-history .bubble").count()==original
   page.screenshot(path=str(ROOT/"workshoproute066-risk-held.png"))
   page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: verified offline workshop suggestion, protected draft, chat insertion only, stale input and ambiguous task held; no model.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
