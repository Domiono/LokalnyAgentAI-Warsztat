"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web,html_document_fixture068 as f
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):queries.append(q);return f.search(q)
def read(u):reads.append(u);return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==[f.QUERY] and reads==[f.URL,f.DOC_URL],(queries,reads)
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from html_document_fixture068 import Q,DOC,PDF,FOLLOW,MISS,BODY,SECOND,URL
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   last=send(Q,"Sprawdziłem publiczne strony","sourcedocument066-research.png")
   expect(last.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href",URL)
   send(PDF,"Nie mam bezpiecznego odczytu tekstu PDF","sourcedocument066-pdf-hold.png")
   doc=send(DOC,"Dokument HTML — zachowane sekcje","htmldocument068-doc.png")
   expect(doc).to_contain_text(BODY);expect(doc).to_contain_text(SECOND);expect(doc).not_to_contain_text("99 V")
   detail=send(FOLLOW,"Nie pobierałem dokumentu ponownie","htmldocument068-detail.png");expect(detail).to_contain_text("[sekcja: Warunki montażu]");expect(detail).to_contain_text(BODY);expect(detail).not_to_contain_text(SECOND)
   send(MISS,"Nie potwierdziłem pasującego fragmentu","htmldocument068-missing.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: linked HTML manual actual body sections, offline condition lookup and PDF held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
