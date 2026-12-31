"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_pair_ram_fixture063 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_pair_ram_fixture063 import Q
 ASK="Mam 5 GB wolnego RAM, czy wystarczy?"
 EXPECTED="Silnik Alfa: zapas 0.93 GiB"
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(ASK,"Najpierw wyszukaj jednoznaczne wymagania RAM","devicefit064-empty.png")
   send(Q,"Oba tematy mają odczytane fragmenty","devicefit064-compare.png")
   last=send(ASK,EXPECTED,"devicefit064-diff.png")
   assert "Silnik Beta: brakuje 2.79 GiB" in last.inner_text() and "nie test uruchomienia" in last.inner_text()
   expect(last.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/a")
   expect(last.get_by_role("link",name="Zobacz stronę S2 (nowa karta)")).to_have_attribute("href","https://example.org/b")
   live=send("Czy moj RAM wystarczy?","Odczyt systemu:","devicefit064-live.png")
   assert "Porównuję lokalnie" in live.inner_text()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: given and live device RAM compared locally to two retained source minima, no device data transmitted")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
