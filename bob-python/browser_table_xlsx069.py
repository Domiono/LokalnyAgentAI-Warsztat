"""Actual desktop dialogue and downloaded workbook byte/cell proof."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from table_xlsx_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir();(project/"untouched.txt").write_bytes(b"untouched")
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',str(project),'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"HOME":td,"USERPROFILE":td})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();return last
   def save(row,body,totals,label):
    link=row.get_by_text("Zapisz arkusz Excel (XLSX)");expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("tablexlsx069-"+label+".xlsx");downloaded.value.save_as(target);check(target.read_bytes(),body,totals)
    page.screenshot(path=str(ROOT/("tablexlsx069-"+label+".png")));return target.read_bytes()
   send(IMPORT,"2 pełnych rekordów")
   held=send(MIXED,"Nie potwierdziłem jednej wklejonej tabeli");expect(held.get_by_text("Zapisz arkusz Excel (XLSX)")).to_have_count(0)
   send(TOTAL,"dodatkowy wiersz dokładnych sum")
   page.goto("about:blank");page.goto(url)
   raw1=save(page.locator("#chat-history .bubble").last,TABLE,True,"totals")
   send(SUMMARY,"Suma: 8,25")
   last=send(PLAIN,"Bez dodatkowych obliczeń");save(last,TABLE,False,"plain")
   send(IMPORT_PRECISE,"2 pełnych rekordów");last=send(TOTAL,"2 wartości o ponad 15 cyfrach");save(last,PRECISION,True,"precision")
   old=page.get_by_text("Zapisz arkusz Excel (XLSX)").first.locator("..");assert save(old,TABLE,True,"historical")==raw1
   send(IMPORT_AGG,"2 pełnych rekordów");held=send(TOTAL,"Tabela zawiera już wiersz");expect(held.get_by_text("Zapisz arkusz Excel (XLSX)")).to_have_count(0)
   assert {f.name:f.read_bytes() for f in project.iterdir()}=={"untouched.txt":b"untouched"}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows actual downloaded XLSX worksheets, totals, precision and retained table context")
