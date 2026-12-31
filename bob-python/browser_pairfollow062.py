"""Actual Windows UI, deterministic synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web
gui.public_status=lambda:True
queries=[];reads=[]
def search(q):
 queries.append(q);path={"Silnik Alfa license":"/a","Silnik Beta license":"/b","Silnik Alfa price":"/c","Silnik Beta price":None,"Silnik Alfa system requirements":"/e","Silnik Beta system requirements":"/f"}[q]
 links=[] if path is None else [{"url":"https://example.org"+path,"label":"Synthetic QA","snippet":"STALE"}]
 if path=="/b":links.append({"url":"https://example.net/d","label":"Wrong"})
 return {"provider":"Synthetic QA","links":links,"query":q}
def read(u):
 reads.append(u)
 body={"a":"Silnik Alfa license MIT permits the example program for testing and modification.","b":"Silnik Beta license Apache permits distribution subject to the synthetic terms.","c":"Silnik Alfa price is 150 units in this synthetic example.","d":"Silnik Delta license is unrelated to the requested product and is a decoy.","e":"Silnik Alfa system requirements include 4 GB RAM in the synthetic example.","f":"Silnik Beta system requirements include 6 GB RAM in the synthetic example."}[u[-1]]
 return public_web.extract(("<title>Synthetic QA</title><p>"+body+"</p>").encode(),u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==["Silnik Alfa license","Silnik Beta license","Silnik Alfa price","Silnik Beta price","Silnik Alfa system requirements","Silnik Beta system requirements"],queries
assert reads==["https://example.org/a","https://example.org/b","https://example.net/d","https://example.org/c","https://example.org/e","https://example.org/f"],reads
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
   last=send("Porównaj w internecie Silnik Alfa i Silnik Beta pod kątem licencji","Oba tematy mają odczytane fragmenty","pairfollow062-both.png")
   for x in ("Silnik Alfa license MIT","Silnik Beta license Apache"):assert x in last.inner_text(),last.inner_text()
   assert "Silnik Delta license" not in last.inner_text()
   expect(last.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/a")
   expect(last.get_by_role("link",name="Zobacz stronę S2 (nowa karta)")).to_have_attribute("href","https://example.org/b")
   last=send("A ile to kosztuje?","Porównanie niepełne","pairfollow062-price.png")
   assert "Silnik Alfa price is 150" in last.inner_text()
   last=send("A pod kątem wymagań sprzętowych?","Oba tematy mają odczytane fragmenty","pairfollow062-ram.png")
   assert "Silnik Alfa system requirements include 4 GB" in last.inner_text() and "Silnik Beta system requirements include 6 GB" in last.inner_text()
   expect(last.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/e")
   expect(last.get_by_role("link",name="Zobacz stronę S2 (nowa karta)")).to_have_attribute("href","https://example.org/f")
   send("A co z moim kontem?","Nie zgaduję","pairfollow062-private.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: pair follow-ups retain both topics across independent facets and a partial result, private held")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
