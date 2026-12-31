"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_more_scope_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[];special=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
def specialized(scope,q):special.append((scope,q));return f.specialized(scope,q)
web_search.search=search;web_search.specialized=specialized;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and special==[('wiki',f.QUERY)]*3 and reads==[f.GENERAL]+f.URLS+[f.DECOY],(queries,special,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_more_scope_fixture069 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q,"Sprawdziłem publiczne strony","scope069-initial.png")
   send(SWITCH,"Wyniki publicznego wyszukiwania","scope069-switch.png")
   send(SELECT,"Sprawdziłem publiczne strony","scope069-selected.png")
   last=send(MORE,EXPECTED,"scope069-more.png");expect(last).to_contain_text("5 kg");expect(last).not_to_contain_text(TRAP)
   send(MORE,HELD,"scope069-held.png")
   send(MORE,LIMIT,"scope069-limit.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: actual scoped public continuation, no unintended general search, exhaustion retains source")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
