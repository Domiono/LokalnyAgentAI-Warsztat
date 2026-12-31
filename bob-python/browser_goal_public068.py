"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,goal_public_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,"falownik Sigma"] and reads==[f.URL,f.URL],(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from goal_public_fixture068 import Q,EXPLICIT,EXPECTED,URL,BODY
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,"Sprawdziłem publiczne strony","goalpublic068-first.png");expect(last).to_contain_text(BODY)
   last=send(Q,EXPECTED,"goalpublic068-cached.png");expect(last).to_contain_text(BODY)
   last=send(Q,EXPECTED,"goalpublic068-repeat.png")
   last.get_by_role("button",name="Zachowany odczyt S1 w WWW").click()
   expect(page.locator("#browser066-panel")).to_be_visible();expect(page.locator("#browser066-current")).to_have_text(URL);expect(page.locator("#browser066-text")).to_contain_text(BODY);expect(page.locator("#browser066-visual")).to_have_attribute("href",URL)
   page.screenshot(path=str(ROOT/"goalpublic068-browser.png"));page.locator("#browser066-share").click();expect(page.locator("#chat-page")).to_be_visible()
   last=send(EXPLICIT,"Sprawdziłem publiczne strony","goalpublic068-explicit.png");expect(last).to_contain_text(BODY)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: authorized natural research, verified source reuse without refetch, explicit refresh")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
