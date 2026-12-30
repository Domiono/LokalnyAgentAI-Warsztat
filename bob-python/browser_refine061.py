"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web
gui.public_status=lambda:True
queries=[];reads=[]
def source(q):
 paths={"kompostownik":"/a","kompostownik cena koszt":"/b","kompostownik wymiarami":"/c"}
 return {"query":q,"provider":"Synthetic QA","links":[{"url":"https://example.org"+paths[q],"label":"Kompostownik","snippet":"STALE"}]}
def search(q):queries.append(q);return source(q)
def site(q):
 queries.append(q);assert q.startswith("site:example.org "),q
 result=source(q.removeprefix("site:example.org "));result["links"].append({"url":"https://example.net/foreign","label":"Wrong"});return result
def read(u):
 reads.append(u)
 body={"a":"Kompostownik sluzy do przetwarzania resztek organicznych na kompost.","b":"Kompostownik cena koszt wynosi 150 zl w tym syntetycznym poradniku.","c":"Kompostownik wymiary wynosza 60 cm szerokosci w tym poradniku."}[u[-1]]
 return public_web.extract(("<title>Kompostownik</title><p>"+body+"</p>").encode(),u)
web_search.search=search;web_search.general_html=site;public_web.read_url=read;gui.main()
assert queries==["kompostownik","kompostownik cena koszt","kompostownik cena koszt","kompostownik wymiarami","site:example.org kompostownik","site:example.org kompostownik cena koszt"],queries
assert reads==["https://example.org/"+x for x in "abbcab"],reads
"""
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True);page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,label):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click();last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(result);expect(page.locator("#chat-send")).to_be_enabled();page.screenshot(path=str(ROOT/label));return last
   send("Przeszukaj internet kompostownik","resztek organicznych","refine061-topic.png")
   a=send("A ile to kosztuje?","150 zl","refine061-price.png")
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/b")
   send("Sprawdź to w internecie","150 zl","refine061-recheck.png")
   a=send("A co z wymiarami?","60 cm","refine061-size.png")
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/c")
   send("A co z moim kontem?","Nie zgaduję","refine061-private.png")
   send("Sprawdź na stronie example.org kompostownik","Badam tylko domenę example.org","refine061-site.png")
   a=send("A ile to kosztuje?","150 zl","refine061-site-price.png");expect(a).to_contain_text("Badam tylko domenę example.org")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: original topic preserved, independent factual facets, private context held, domain scope retained")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
