"""Actual Chromium read-only chat starters; synthetic public pages, no inference."""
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
 test=d/"main.py";test.write_text("x = 1")
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':360,'height':780});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=30000)
   requests=[];page.on("request",lambda r:requests.append(r.url))
   source=page.locator("#chat-starters summary");options=page.locator("#chat-starter-options button");entry=page.locator("#chat-input")
   source.click();expect(options).to_have_count(3);assert "S2" not in page.locator("#chat-starter-options").inner_text()
   entry.fill("moja niewysłana wiadomość");options.filter(has_text="Sprawdzenie projektu").click();expect(entry).to_have_value("moja niewysłana wiadomość")
   entry.fill("");before=len(requests);options.filter(has_text="Sprawdzenie projektu").click();expect(entry).to_have_value("Sprawdź składnię projektu");expect(page.locator("#chat-history .bubble")).to_have_count(0);assert len(requests)==before
   page.screenshot(path=str(ROOT/"starters053-insert.png"))
   entry.fill("Co to jest fotosynteza?");page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble").last).to_contain_text("Sprawdziłem publiczne strony (2");expect(page.locator("#chat-send")).to_be_enabled()
   source.click();expect(options).to_have_count(3);expect(options.filter(has_text="Przeczytany fragment S2")).to_be_visible();page.screenshot(path=str(ROOT/"starters053-research.png"))
   count=page.locator("#chat-history .bubble").count();before=len(requests);options.filter(has_text="Przeczytany fragment S2").click();expect(entry).to_have_value("Pokaż odczyt źródła S2");expect(page.locator("#chat-history .bubble")).to_have_count(count);assert len(requests)==before
   page.locator("#chat-send").click();expect(page.locator("#chat-history .bubble").last).to_contain_text("wykorzystuje swiatlo sloneczne")
   assert test.read_text()=="x = 1"
   expect(page.locator("#chat-send")).to_be_enabled()
   expect(page.locator("#chat-progress")).to_contain_text("Gotowe")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Chromium: narrow 360px, inert insertion, draft preserved, S2 only after two saved reads, explicit send works, file unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
