"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,web_search,public_web
gui.public_status=lambda:True
search_calls=[];calls=[]
def search(q):
 assert q=="fotosynteza",q
 search_calls.append(q);assert len(search_calls)<=2,search_calls
 urls=["https://example.org/a","https://example.net/b"]
 if len(search_calls)==2:urls+=["https://example.edu/c","https://example.com/d"]
 return {"query":q,"provider":"Synthetic public fixture","links":[{"url":u,"label":"fixture","snippet":""} for u in urls]}
def reader(u):
 assert u not in calls,calls;calls.append(u)
 return public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)
web_search.search=search;public_web.read_url=reader;gui.main()
assert len(search_calls)==2 and calls==["https://example.org/a","https://example.net/b","https://example.edu/c","https://example.com/d"],(search_calls,calls)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,absent=None):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    if absent:assert absent not in last.inner_text(),last.inner_text()
    page.screenshot(path=str(ROOT/name))
    return last
   send("Co to jest fotosynteza?","Sprawdziłem publiczne strony (2","bundle054-first.png")
   send("Poszukaj innych źródeł","Sprawdziłem publiczne strony (2","bundle054-second.png")
   last=send("Podsumuj wszystkie znalezione źródła","Zapisane odczyty z tego researchu: 4 źródeł","bundle054-combined.png")
   assert last.locator("a",has_text="Zobacz stronę S").count()==4
   for n,u in enumerate(["https://example.org/a","https://example.net/b","https://example.edu/c","https://example.com/d"],1):
    expect(last.locator("a",has_text="Zobacz stronę S"+str(n))).to_have_attribute("href",u)
   send("Pokaż odczyt źródła S4","Źródło S4","bundle054-source4.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: two research rounds consolidated four verified clickable sources, source 4 readable, no extra search/read or inference",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
