"""Actual Windows UI with controlled synthetic network boundary."""
import os,sys,subprocess,tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SERVER=r"""
import gui,web_search,public_web
gui.public_status=lambda:True
searches=[];reads=[]
def search(q):
 assert q=="fotosynteza",q
 searches.append(q)
 if len(searches)>2:raise OSError("synthetic outage")
 return {"query":q,"provider":"Synthetic QA","links":[{"url":("https://example.net/" if x=="b" else "https://example.org/")+x,"label":"Fotosynteza","snippet":"STALE"} for x in ("ab" if len(searches)==1 else "c")]}
def read(u):
 reads.append(u)
 body="Fotosynteza nowy odczyt potwierdza rzeczywista zawartosc strony." if u.endswith("/c") else "Fotosynteza przeksztalca energie swiatla na energie chemiczna."
 return public_web.extract(("<title>Fotosynteza</title><p>"+body+"</p>").encode(),u)
web_search.search=search;public_web.read_url=read;gui.main()
assert searches==["fotosynteza"]*3 and reads==["https://example.org/a","https://example.net/b","https://example.org/c"],(searches,reads)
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
   send("Sprawdź to w internecie","Podaj konkretny publiczny temat","verify061-hold.png")
   send("Wyszukaj w internecie fotosynteza","Wyniki publicznego wyszukiwania","verify061-list.png")
   a=send("Sprawdź to w internecie","bez ponownego wyszukiwania","verify061-read.png")
   expect(a).to_contain_text("energie chemiczna");expect(a).not_to_contain_text("STALE")
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/a")
   a=send("Zweryfikuj te informacje w sieci","nowy odczyt","verify061-fresh.png")
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href","https://example.org/c")
   send("Sprawdź w internecie","Nie będę zgadywać","verify061-offline.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0,err
  print("PASS Windows actual UI: explicit contextual fact-check, stored reads, fresh source, outage, no unsafe context")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
