"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_synthesis_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,"masa silnika Vega",f.CURRENT_Q,f.CURRENT_Q,f.UNKNOWN_Q] and len(reads)==9,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_synthesis_fixture068 import Q,EXPLICIT,CONFLICT,NUMERIC,CURRENT,CURRENT_NOTE,UNKNOWN,URLS
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,CONFLICT,"synthesis068-conflict.png")
   expect(last).to_contain_text(NUMERIC[0]);expect(last).to_contain_text(NUMERIC[1]);expect(last).not_to_contain_text("99 kg")
   for i,x in enumerate(URLS,1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   last=send(Q,"Korzystam lokalnie z poprzedniego potwierdzonego odczytu","synthesis068-cache.png");expect(last).to_contain_text(CONFLICT)
   send(EXPLICIT,CONFLICT,"synthesis068-fresh.png")
   last=send(CURRENT,CURRENT_NOTE,"synthesis068-current.png");expect(last).to_contain_text("2025-01-02")
   send(CURRENT,CURRENT_NOTE,"synthesis068-current-again.png")
   send(UNKNOWN,"Nie odnalazłem pełnego dopasowania w odczytanych cytatach.","synthesis068-unknown.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: local synthesis of actual conflicting body, cached repeat, fresh current, missing evidence")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
