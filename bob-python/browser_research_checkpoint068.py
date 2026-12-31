"""Actual loopback stream disconnect mid-second page, persistence, no auto replay."""
from playwright.sync_api import sync_playwright,expect
import os,sys,subprocess,tempfile,json,time,sqlite3,urllib.request,urllib.parse,http.client,socket
from pathlib import Path
from research_checkpoint_fixture068 import *
SERVER=r'''
import time,os
from pathlib import Path
import gui,web_search,public_web,research_stop059,research_checkpoint_fixture068 as f
gui.public_status=lambda:True
signals=Path(os.environ["BOB_QA_SIGNALS"]);queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):
 reads.append(u)
 if u==f.URLS[1] and reads.count(u)==1:
  (signals/"second").touch()
  until=time.monotonic()+15
  while time.monotonic()<until:
   research_stop059.check();time.sleep(.025)
  raise AssertionError("Stop was not observed")
 return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,f.QUERY] and reads==[f.URLS[0],f.URLS[1],f.URLS[1]],(queries,reads)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);memory=d/"memory.sqlite";env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_SIGNALS":td}
 proc=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(memory),"--no-browser","--photo-only"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  addr=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(addr);expect.set_options(timeout=30000)
   def send(q):page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
   def last(t):expect(page.locator("#chat-history .bubble").last).to_contain_text(t);expect(page.locator("#chat-send")).to_be_enabled()
   send(Q);deadline=time.monotonic()+10
   while not (d/"second").exists() and time.monotonic()<deadline:time.sleep(.03)
   assert (d/"second").exists()
   page.locator("#research-stop").click();last(STOPPED)
   page.screenshot(path="checkpoint068-stopped.png")
   send(RESUME);last(RESUMED);expect(page.locator("#chat-history .bubble").last).to_contain_text(BODY[0]);page.screenshot(path="checkpoint068-resumed.png")
   send(MORE);last(BODY[1]);page.screenshot(path="checkpoint068-continue.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=proc.communicate(timeout=10);assert proc.returncode==0,err
  print("PASS Windows actual UI: cancel in-flight, saved first citation, offline resume, explicit continuation only missing URL")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
