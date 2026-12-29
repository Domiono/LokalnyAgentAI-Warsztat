"""Actual Windows UI: recover from two failed sources; local search prior chat."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,web_search,public_web
gui.public_status=lambda:True
urls=['https://example.org/a','https://example.net/b','https://example.com/c','https://example.edu/d','https://example.info/e']
calls=[]
def search(q):
 assert q=="fotosynteza",q
 return {"provider":"Synthetic public fixture","links":[{"url":u} for u in urls]}
def reader(u):
 calls.append(u);assert len(calls)<=5,calls
 if u==urls[0]:raise public_web.RateLimit("synthetic 429")
 if u==urls[1]:raise ValueError("unavailable")
 word={urls[2]:"chemiczna",urls[3]:"biologiczna",urls[4]:"fotonowa"}[u]
 return public_web.extract(("<title>Fotosynteza "+word+"</title><p>Fotosynteza to proces, dla którego energia "+word+" ma znaczenie w tym syntetycznym materiale.</p>").encode(),u)
web_search.search=search;public_web.read_url=reader;gui.main()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18084','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last.inner_text()
   ans=send("Co to jest fotosynteza?","Sprawdziłem publiczne strony (3","historyfallback052-research.png")
   assert "example.org/a" not in ans and "example.net/b" not in ans and "fotonowa" in ans
   for i in range(2):
    ans=send("Znajdź w rozmowie fotonowa","Lokalne wyszukiwanie w zachowanej rozmowie",f"historyfallback052-search{i}.png")
    assert ans.count("• Bob:")==1 and "fotonowa" in ans
   send("Znajdź w rozmowie nieistniejacy_wynik","Nie znalazłem tej frazy","historyfallback052-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: two failed sources recovered to three actual reads; local chat search no repeated fetch, previous hits not duplicated",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
