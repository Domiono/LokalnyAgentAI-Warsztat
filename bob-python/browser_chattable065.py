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
   send("Dane do analizy: miesiac;przychod;koszt | Styczen;100;25 | Luty;55,5;12,5","2 pełnych rekordów","chattable065-import.png")
   send("Podsumuj kolumne przychod z wklejonej tabeli","Suma: 155,5; średnia: 77,75; minimum: 55,5; maksimum: 100","chattable065-summary.png")
   send("Porownaj sumy kolumn przychod i koszt z wklejonej tabeli","różnica pierwszej minus druga: 118","chattable065-compare.png")
   send("Podsumuj kolumne brak z wklejonej tabeli","Nie znalazłem jednej","chattable065-needs-column.png")
   send("Podsumuj kolumne koszt z wklejonej tabeli","Suma: 37,5","chattable065-retry.png")
   send("Dane do analizy: miesiac;kwota | x;10 | y;","Nie potwierdziłem poprawnej tabeli","chattable065-malformed.png")
   send("Podsumuj kolumne kwota z wklejonej tabeli","Nie mam potwierdzonej tabeli","chattable065-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: direct pasted numeric table, exact summaries/comparison, missing column correction and malformed data held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
