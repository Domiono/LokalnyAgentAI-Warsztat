"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,web_capability_fixture066 as f
gui.public_status=lambda:True
reads=[]
def read(u):reads.append(u);return f.read(u)
def unexpected(*a):raise AssertionError("Unexpected search")
web_search.search=unexpected;web_search.specialized=unexpected;public_web.read_url=read;gui.main()
assert reads==[f.URL,f.FAIL_URL],reads
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from web_capability_fixture066 import QUESTIONS,READ,FAILED
 from web_capability066 import BASE,CORRECT,TOPIC,OK,FAIL,request
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    before=page.locator("#chat-history .bubble").count();page.locator("#chat-input").fill(text);page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble")).to_have_count(before+2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   for i,q in enumerate(QUESTIONS):send(q,TOPIC if request(q)=="topic" else CORRECT if request(q)=="dissent" else BASE,"webcap066-"+str(i)+".png")
   send(READ,"Odczytałem publiczną stronę","webcap066-read.png")
   send(QUESTIONS[0],OK,"webcap066-success-context.png")
   send(QUESTIONS[1],OK,"webcap066-success-dissent.png")
   send(FAILED,"Nie udało się odczytać","webcap066-failed.png")
   send(QUESTIONS[0],FAIL,"webcap066-failed-context.png")
   send(QUESTIONS[1],FAIL,"webcap066-failed-dissent.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: capability and dissent routed without model; success/failure states from fixture reads, exact two GETs")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
