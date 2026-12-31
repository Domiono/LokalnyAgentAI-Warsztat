"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,public_feed058,feed_research_fixture067 as f
gui.public_status=lambda:True
queries=[];reads=[];feeds=[]
def search(q):queries.append(q);raise AssertionError("Unexpected external search")
def read(u):reads.append(u);return f.read(u)
def fetch(u):feeds.append(u);return f.fetch(u)
web_search.search=search;public_web.read_url=read;public_feed058.fetch=fetch;gui.main()
assert queries==[] and reads==f.READS and feeds==[f.FEED],(queries,reads,feeds)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from feed_research_fixture067 import Q,FOLLOW,EXPECTED,SELECTED,BODY
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,"nie odczytałem artykułu","feedresearch067-first.png")
   detail=send(FOLLOW,EXPECTED,"feedresearch067-follow.png")
   for i,x in enumerate(SELECTED,1):expect(detail.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   expect(detail).to_contain_text(BODY[1]);expect(detail).to_contain_text(BODY[3]);expect(detail).not_to_contain_text(BODY[2])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: saved feed topic leads to actual matching article reads, no metadata-only claims")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
