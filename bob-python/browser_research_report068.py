"""Actual Windows native chat UI + saved local TXT, synthetic public body."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_report_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_report_fixture068 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(addr);expect.set_options(timeout=30000)
   def send(q,t):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(t);expect(page.locator("#chat-send")).to_be_enabled();return last
   send(Q,"Sprawdziłem publiczne strony")
   last=send(REPORT,"Przygotowałem lokalny raport")
   with page.expect_download() as downloading:last.get_by_text("Zapisz raport źródeł (TXT)").click()
   path=d/"evidence.txt";downloading.value.save_as(path);raw=path.read_text(encoding="utf-8")
   assert LABEL in raw and "Pominięto cytat mogący zawierać dane wrażliwe" in raw and "test@example.org" not in raw and "UNVERIFIED" not in raw and "99 kg" not in raw
   for i,u in enumerate(URLS,1):assert f"[S{i}] {u}" in raw and DATES[i-1]+" (deklaracja strony)" in raw
   for v in INTRO+NUM:assert v in raw
   assert "UTC" in raw and "nie dowodzą prawdziwości" in raw
   (ROOT/"report068-evidence.txt").write_text(raw,encoding="utf-8");page.screenshot(path=str(ROOT/"report068-evidence.png"))
   last=send(LIST,"Przygotowałem lokalny raport")
   with page.expect_download() as downloading:last.get_by_text("Zapisz raport źródeł (TXT)").click()
   path=d/"list.txt";downloading.value.save_as(path);listing=path.read_text(encoding="utf-8")
   assert "Liczba potwierdzonych odczytów: 3" in listing and not any(v in listing for v in INTRO+NUM+[PRIVATE])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=10);assert p.returncode==0,err
  print("PASS Windows actual saved TXT: indexed citations, exact source IDs/dates, sensitive omission, distinct metadata-only list, no GET")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
