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
 return {"query":q,"provider":"Synthetic public fixture","links":[{"url":"https://example.org/a","label":"A","snippet":""},{"url":"https://example.net/b","label":"B","snippet":""}]}
def reader(u):
 calls.append(u);assert len(calls)<=2,calls
 return public_web.extract(b"<title>Fotosynteza A</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>" if u.endswith('/a') else b"<title>Fotosynteza B</title><p>Fotosynteza wykorzystuje swiatlo sloneczne w procesie biologicznym.</p>",u)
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
   send("Przeczytaj te wyniki","Najpierw wyszukaj","follow054-empty.png")
   send("Wyszukaj w internecie fotosynteza","Wyniki publicznego wyszukiwania","follow054-search.png","Sprawdziłem publiczne strony")
   last=send("Przeczytaj te wyniki i podsumuj","Sprawdziłem publiczne strony (2","follow054-read.png")
   expect(last).to_contain_text("bez ponownego wyszukiwania")
   send("Pokaż odczyt źródła S2","wykorzystuje swiatlo sloneczne","follow054-s2.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: one explicit public search followed by two reads of saved results, no second search or inference, source followup",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
