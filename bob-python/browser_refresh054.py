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
 search_calls.append(q);assert len(search_calls)==1,search_calls
 return {"query":q,"provider":"Synthetic public fixture","links":[{"url":"https://example.org/a","label":"fixture","snippet":""}]}
def reader(u):
 assert u=="https://example.org/a" and len(calls)<2,(u,calls)
 calls.append(u)
 if len(calls)==1:return public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza stary fragment zawiera kilka wyrazow dla testu.</p>",u)
 return public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza nowy fragment informacyjny zawiera inne wyrazy.</p>",u)
web_search.search=search;public_web.read_url=reader;gui.main()
assert len(search_calls)==1 and len(calls)==2,(search_calls,calls)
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
   send("Co to jest fotosynteza?","Sprawdziłem publiczne strony (1","refresh054-first.png")
   send("Odśwież źródło S2","Nie ma takiego potwierdzonego źródła","refresh054-held.png")
   last=send("Odśwież źródło S1","Ponowny odczyt tego samego publicznego źródła","refresh054-fresh.png")
   body=last.inner_text();assert "1/2 poprzednich fragmentów" in body and "nowy fragment" in body and "To nie dowód zmiany całej strony" in body,body
   send("Znajdź na tej stronie nowy","nowy fragment","refresh054-followup.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: verified exact source explicitly refreshed; stale source refused; new capture and bounded comparison, fresh local followup",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
