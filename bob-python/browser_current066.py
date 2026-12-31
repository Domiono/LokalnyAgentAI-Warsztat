"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,current_research_fixture066 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.SEARCH,f.SEARCH2] and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from current_research_fixture066 import Q,Q2,EXPECTED,URLS,BODY
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,EXPECTED,"current066-first.png")
   for i,x in enumerate(URLS[:2],1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   expect(last).to_contain_text("2020-05-01 (deklaracja strony)");expect(last).to_contain_text("brak deklaracji")
   expect(last).to_contain_text("Nie potwierdzam, że znalezione informacje są najnowsze");expect(last).not_to_contain_text("UNVERIFIED")
   detail=send(Q2,EXPECTED,"current066-second.png");expect(detail).to_contain_text(BODY[2])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: natural temporal question automatically reads sources and discloses publication dates")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
