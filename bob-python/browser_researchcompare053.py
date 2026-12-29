"""Actual Chromium chat, two synthetic public reads, numbered offline followups."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import gui,web_search,public_web
gui.public_status=lambda:True
calls=[]
def search(q):
 assert q=="fotosynteza",q
 return {"provider":"Synthetic public fixture","links":[{"url":"https://example.org/a"},{"url":"https://example.net/b"}]}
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
   send("Chcę się dowiedzieć, co to jest fotosynteza?","Sprawdziłem publiczne strony (2","researchcompare053-initial.png")
   send("Porównaj źródła pod kątem chemiczna","Brak fragmentu zawierającego wszystkie hasła","researchcompare053-compare.png","wykorzystuje swiatlo sloneczne")
   last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text("przeksztalca energie");expect(last).to_contain_text("[S1]");expect(last).to_contain_text("[S2]")
   send("Pokaż odczyt źródła S2","wykorzystuje swiatlo sloneczne","researchcompare053-s2.png","przeksztalca energie")
   send("Znajdź w źródle S1 chemiczna","przeksztalca energie","researchcompare053-s1.png","wykorzystuje swiatlo sloneczne")
   send("Pokaż odczyt źródła S9","Nie ma takiego","researchcompare053-invalid.png")
   send("Pokaż odczyt źródła 2","Nie pobierałem strony ponownie","researchcompare053-repeat.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: explicit comparison shows exact matching S1 and absent snippet S2 without new network/model, preserves S2 followup",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
