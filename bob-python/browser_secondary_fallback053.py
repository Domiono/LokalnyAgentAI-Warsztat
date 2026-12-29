"""Actual chat research on Windows with three bounded synthetic search boundaries."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,web_search,public_web,docs_discovery
gui.public_status=lambda:True
calls=[]
def failure(q):
 assert q=="python",q
 calls.append("general")
 raise ValueError("Synthetic general unavailable")
def docs(q):
 assert q=="python",q
 calls.append("docs")
 raise ValueError("Synthetic official inventory unavailable")
def limited(scope,q):
 assert q=="python",q
 calls.append(scope)
 if scope=="github":raise ValueError("Synthetic GitHub unavailable")
 assert scope=="wiki" and calls==["docs","general","github","wiki"],calls
 return {"provider":"Wyniki tylko z polskiej Wikipedii","links":[{"url":"https://pl.wikipedia.org/wiki/Python","label":"Python","snippet":"unverified snippet"}]}
def reader(u):
 calls.append("read");assert calls==["docs","general","github","wiki","read"],calls
 assert u=="https://pl.wikipedia.org/wiki/Python",u
 return public_web.extract(b"<title>Python</title><p>Python interpretuje kod w jezyku skryptowym i wspiera wiele bibliotek.</p>",u)
docs_discovery.search=docs;web_search.general_html=failure;web_search.specialized=limited;public_web.read_url=reader;gui.main()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator('#chat-input').fill("Jak działa Python?");page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last
   expect(last).to_contain_text("Publiczne repozytoria GitHub niedostępne")
   expect(last).to_contain_text("Wyniki tylko z polskiej Wikipedii")
   expect(last).to_contain_text("Python interpretuje kod")
   expect(last).to_contain_text("Jedna witryna")
   assert "unverified snippet" not in last.inner_text()
   expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/"secondaryfallback053.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: official inventory/general/technical repo unavailable, distinct Wikipedia fallback only once, verified read and honest scope; no snippet invention")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
