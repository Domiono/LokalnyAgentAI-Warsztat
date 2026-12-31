"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,current_paraphrase_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.SEARCHES[0],*f.SEARCHES] and reads==f.URLS[:2]+f.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from current_paraphrase_fixture068 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   for n in range(2):
    last=send(Q,NOTE,"currentpara068-version"+str(n)+".png");expect(last).to_contain_text(DATE[1])
   last=send(Q2,NOTE,"currentpara068-price.png");expect(last).to_contain_text(BODY[2])
   send("Ile za rok?","1200.00 PLN","currentpara068-price-calc.png")
   last=send(Q3,NOTE,"currentpara068-lead.png");expect(last).to_contain_text(BODY[3])
   send(Q4,"Nie potwierdziłem aktualnych informacji","currentpara068-offline.png")
   send(PRIV,HOLD,"currentpara068-private-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: natural current paraphrases, fresh repeat, local conditional price arithmetic, failure and privacy hold")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
