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
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Jaki jest kurs euro?","NBP, tabela A: 1 EUR =","nbp057-live.png")
   import re
   from decimal import Decimal,ROUND_HALF_UP
   first=last.inner_text();m=re.search(r"1 EUR = (\d+(?:\.\d+)?) PLN",first);assert m and re.search(r"data publikacji \d{4}-\d{2}-\d{2}",first) and "https://api.nbp.pl/api/exchangerates/rates/a/eur/" in first
   calculated=(Decimal(m[1])*Decimal("100.50")).quantize(Decimal("0.01"),rounding=ROUND_HALF_UP)
   last=send("Przelicz 100,50 EUR na PLN według NBP","Zapisany odczyt, bez ponownego łączenia","nbp057-cache.png")
   assert f"100.50 EUR ≈ {calculated} PLN" in last.inner_text() and "To nie kurs transakcyjny" in last.inner_text()
   send("Sprawdz kurs NBP ZZZ","Nie potwierdziłem kursu średniego NBP","nbp057-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: live official NBP rate dated source, local conversion and cache, unknown currency held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
