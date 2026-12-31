"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_units_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==["Urządzenie Alfa masy","Urządzenie Beta masy"] and reads==f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_units_fixture069 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,"Pola z pasującym odczytem: 2/2","units069-first.png")
   for i,x in enumerate(URLS,1):expect(last.get_by_role("link",name=f"Zobacz stronę S{i} (nowa karta)")).to_have_attribute("href",x)
   detail=send(FOLLOW,EXPECTED,"units069-difference.png")
   expect(detail).to_contain_text("Urządzenie Alfa: 7.5 kg [S1]");expect(detail).to_contain_text("Urządzenie Beta: 4000 g [S2]");expect(detail).to_contain_text(CONVERT)
   last=send(TRACE,TRACE_EXPECT,"units069-trace.png");expect(last).to_contain_text(BODY[0]);expect(last).to_contain_text(BODY[1])
   send(FOLLOW,EXPECTED,"units069-difference-again.png")
   last=send(TRACE_INPUT,INPUT_EXPECT,"units069-input.png");expect(last).to_contain_text(BODY[1]);expect(last).not_to_contain_text(BODY[0])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: offline physical measurement comparison from actual source matrix")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
