"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,site_explore_fixture065 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);raise AssertionError('unexpected search')
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[] and len(reads)==4 and reads[1:]==[f.URLS[1],f.URLS[3],f.URLS[2]],(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from site_explore_fixture065 import Q,FOLLOW,BAD,EXPECTED
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q,"Odczytałem publiczną stronę","siteexplore065-page.png")
   last=send(FOLLOW,EXPECTED,"siteexplore065-found.png")
   for i,x in enumerate(("https://example.com/instrukcja","https://example.com/poradnik"),1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   send(BAD,"Nie wysyłam prywatnego kontekstu","siteexplore065-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: bounded depth-two same-domain traversal, actual text matches, no external search or private links")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
