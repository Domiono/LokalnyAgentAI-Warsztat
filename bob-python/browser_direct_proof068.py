"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,direct_proof_fixture068 as f
gui.public_status=lambda:True
reads,read=f.fixture();queries=[]
def search(q):queries.append(q);raise AssertionError("Unexpected broad search")
web_search.search=search;public_web.read_url=read;gui.main()
assert not queries and reads==f.URLS[:2]+f.URLS[:1]+f.URLS[2:5],(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from direct_proof_fixture068 import *
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q,INCOMPLETE,"directproof068-missing.png")
   send("Szukaj dalej","Podaj dwa nowe adresy","directproof068-broad-held.png")
   send(RETRY,SHARED,"directproof068-retried.png")
   send(RETRY,"Nie ma jednego brakującego odczytu","directproof068-no-extra.png")
   last=send(Q2,INCOMPLETE,"directproof068-partial.png");expect(last).not_to_contain_text("9 kg:")
   send(Q3,"Nie liczę go jako drugiego źródła","directproof068-alias.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: failed direct slot, single retry, shared body, partial comparison, duplicate redirect without extra GET")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
