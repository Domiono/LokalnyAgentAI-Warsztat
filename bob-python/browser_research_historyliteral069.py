"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_historyliteral_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);raise AssertionError(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[] and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_historyliteral_fixture069 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send("Otworz "+URLS[0],"Odczytałem publiczną stronę","historyliteral069-first.png")
   last=send(Q,HOLD,"historyliteral069-cold.png")
   for v in (METADATA,REVERSE,SPLIT,"UNVERIFIED"):expect(last).not_to_contain_text(v)
   page.locator("#browser066-toggle").click();expect(page.locator("#browser066-panel")).to_be_visible()
   page.locator("#browser066-address").fill(URLS[1]);page.locator("#browser066-open").click();expect(page.locator("#browser066-current")).to_have_text(URLS[1]);expect(page.locator("#browser066-text")).to_contain_text(GOOD)
   page.locator("#browser066-share").click();expect(page.locator("#chat-page")).to_be_visible();expect(page.locator("#chat-history .bubble").last).to_contain_text(GOOD)
   for q,want,label in [(Q,SUCCESS,"exact"),(BAD,MALFORMED,"malformed"),(H,SUCCESS,"history"),(MISSING,HOLD,"missing")]:
    last=send(q,want,"historyliteral069-"+label+".png")
    if label!="second":
     for v in (METADATA,REVERSE,SPLIT,"UNVERIFIED"):expect(last).not_to_contain_text(v)
    if label in ("exact","history"):expect(last).to_contain_text(GOOD)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: exact saved-body phrase lookup across two pages and negative guards")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
