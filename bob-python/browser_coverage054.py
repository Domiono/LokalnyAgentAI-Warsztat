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
 return {"query":q,"provider":"Synthetic public fixture","links":[{"url":"https://example."+domain+"/"+path,"label":path,"snippet":""} for domain,path in [("org","a"),("net","b"),("com","c"),("net","d"),("edu","e")]]}
def reader(u):
 calls.append(u);assert len(calls)<=4,calls
 if u.endswith('/b'):raise public_web.RateLimit("synthetic 429")
 if u.endswith('/c'):raise OSError("private diagnostics")
 if u.endswith('/e'):return public_web.extract(b"<title>Other</title><p>Unrelated generic sentence with sufficient textual length.</p>",u)
 assert u.endswith('/a'),u
 return public_web.extract(b"<title>Fotosynteza A</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)
web_search.search=search;public_web.read_url=reader;gui.main()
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
   last=send("Co to jest fotosynteza?","Zakres sprawdzenia: 4/5 możliwych odczytów, 1 pasujących stron","coverage054-partial.png","private diagnostics")
   expect(last).to_contain_text("limit 1, błąd odczytu 1, brak pasującej treści 1")
   expect(last).to_contain_text("Bez próby odczytu: 1")
   expect(last.locator("a",has_text="Zobacz stronę S1")).to_have_attribute("href","https://example.org/a")
   assert last.locator("a",has_text="Zobacz stronę S").count()==1
   for u in ("https://example.net/b","https://example.com/c","https://example.net/d","https://example.edu/e"):
    assert u not in last.inner_text()
   send("Pokaż odczyt źródła S1","przeksztalca energie","coverage054-source.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: partial public research reports actual rate limit, read error, irrelevant result and skipped result; only genuine read cited",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
