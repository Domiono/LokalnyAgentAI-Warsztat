"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_price_total_fixture064 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_price_total_fixture064 import Q,Q2,ASK,ASK6,EXPECTED
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(ASK,"Nie mam jednoznacznej ceny miesięcznej","pricetotal064-empty.png")
   send(Q,"Mam dwa pasujące odczyty","pricetotal064-prices.png")
   last=send(ASK,EXPECTED,"pricetotal064-annual.png")
   assert "12.49 PLN miesięcznie" in last.inner_text() and "[S1], [S2]" in last.inner_text() and "nie potwierdzona oferta roczna" in last.inner_text()
   for i,x in enumerate(("https://example.com/alfa","https://example.net/alfa"),1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   send(ASK6,"74.94 PLN","pricetotal064-six.png")
   send(Q2,"Mam dwa pasujące odczyty","pricetotal064-conflicting.png")
   send(ASK,"niejednoznaczne lub różne ceny miesięczne","pricetotal064-hold.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: annual and six-month totals from real preserved synthetic-source quotes, conflict held and no followup network")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
