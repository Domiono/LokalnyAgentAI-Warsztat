"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_platform_fixture064 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==f.QUERIES and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_platform_fixture064 import Q,FOLLOW,BAD,EXPECTED
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(FOLLOW,"Podaj nazwę jednego publicznego programu","platform064-empty.png")
   last=send(Q,EXPECTED,"platform064-android.png")
   assert "decoy" not in last.inner_text() and "nie test instalacji" in last.inner_text()
   for i,x in enumerate(("https://example.com/android","https://example.net/android"),1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   last=send(FOLLOW,"deklaracje są sprzeczne","platform064-windows.png")
   for i,x in enumerate(("https://example.com/windows","https://example.net/windows"),1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   send(BAD,"Nie wysyłam prywatnego kontekstu","platform064-private.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: actual platform claim research with adaptive retry, scoped follow-up and conflict hold")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
