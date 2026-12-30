"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script='import gui,web_search,public_web\ngui.public_status=lambda:True\ncalls=[]\ndef prohibited(q):raise AssertionError("Unexpected search")\ndef read(u):\n calls.append(u);assert len(calls)<=2,calls\n assert u in ["https://example.org/a","https://example.net/b"],u\n return public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)\nweb_search.search=prohibited;web_search.general_html=prohibited;public_web.read_url=read;gui.main()\nassert calls==["https://example.org/a","https://example.net/b"],calls\n'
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
   last=send("Porównaj strony https://example.org/a i https://example.net/b pod kątem fotosynteza","Porównuję wyłącznie dwa wskazane adresy","direct055-two.png")
   for i,u in enumerate(["https://example.org/a","https://example.net/b"],1):expect(last.locator("a",has_text="Zobacz stronę S"+str(i))).to_have_attribute("href",u)
   send("Szukaj dalej","Podaj dwa nowe adresy","direct055-held.png")
   send("Pokaż odczyt źródła S2","Źródło S2","direct055-source2.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: two explicit public URLs read, actual S2 evidence, broader continuation held without search; exact two reads",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
