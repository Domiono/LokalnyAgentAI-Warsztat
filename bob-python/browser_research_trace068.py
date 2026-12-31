"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,research_trace_fixture068 as f,research_measure_fixture067 as m
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q) if q==f.QUERY else m.search(q)
def read(u):reads.append(u);return f.read(u) if u in f.URLS else m.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY,"Urządzenie Alfa masy","Urządzenie Beta masy"] and reads==f.URLS+[f.URLS[1]]+m.URLS,(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from research_trace_fixture068 import Q,ASK,CHOOSE,SECOND,CERTAIN,FRESH,CHOICE_EXPECTED,RESOLVE_EXPECTED,SOURCE_EXPECTED,CERTAIN_EXPECTED,CONFLICT,NUMERIC,URLS
 from research_measure_fixture067 import Q as MATRIX_Q,FOLLOW as MATRIX_FOLLOW,EXPECTED as MATRIX_EXPECTED,BODY as MATRIX_BODY
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send(Q,CONFLICT,"trace068-initial.png")
   last=send(ASK,CHOICE_EXPECTED,"trace068-choices.png");expect(last).to_contain_text("5 kg [S1]");expect(last).to_contain_text("7 kg [S2]")
   last=send(CHOOSE,RESOLVE_EXPECTED,"trace068-resolved.png");expect(last).to_contain_text(NUMERIC[1]);expect(last).not_to_contain_text(NUMERIC[0])
   last=send(SECOND,SOURCE_EXPECTED,"trace068-source.png");expect(last).to_contain_text(NUMERIC[1])
   last=send(CERTAIN,CERTAIN_EXPECTED,"trace068-certain.png");expect(last).to_contain_text(CONFLICT)
   send(FRESH,"Ponowny odczyt tego samego publicznego źródła","trace068-refresh.png")
   send(MATRIX_Q,"Pola z pasującym odczytem: 2/2","trace068-matrix.png")
   send(MATRIX_FOLLOW,MATRIX_EXPECTED,"trace068-difference.png")
   last=send(ASK,"To różnica obliczona lokalnie","trace068-derived.png")
   expect(last).to_contain_text(MATRIX_BODY[0]);expect(last).to_contain_text(MATRIX_BODY[1])
   send(MATRIX_FOLLOW,MATRIX_EXPECTED,"trace068-difference-again.png")
   last=send("Skąd 7.5 kg?","To wartość wejściowa","trace068-input-proof.png");expect(last).to_contain_text(MATRIX_BODY[0]);expect(last).not_to_contain_text(MATRIX_BODY[1])
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: local evidence cursor, derived arithmetic proof and explicit refresh only")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
