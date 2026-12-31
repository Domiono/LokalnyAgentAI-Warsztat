"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_recovery_body_fixture069 as f
gui.public_status=lambda:True
queries=[];reads=[];special=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
def specialized(scope,q):special.append((scope,q));return f.specialized(scope,q)
web_search.search=search;web_search.specialized=specialized;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and special==[('wiki',f.QUERY)] and reads==f.READS,(queries,special,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_recovery_body_fixture069 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q,RESTRICTED,"recoverybody069-research.png")
   last=send(FOLLOW,EXPECTED,"recoverybody069-alternatives.png");expect(last).to_contain_text(DISTINCT);expect(last).to_contain_text("Deklarowane wspólne pochodzenie z [S1], [S2]");expect(last).not_to_contain_text(TRAP)
   send(FOLLOW,"Nie znalazłem pasujących, bezpiecznych odnośników","recoverybody069-no-more.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: observed public references only, duplicate/publisher signals and new actual body without independence claim")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
